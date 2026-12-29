import shutil
from pathlib import Path
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.invoice import Invoice, InvoiceStatus
from app.schemas.invoice import UploadResponse
from app.services.file_utils import compute_file_hash, get_extension
from app.services.deduplication import find_duplicate_by_hash
from app.services.pipeline import run_extraction_pipeline

router = APIRouter(prefix="/api/invoices", tags=["invoices"])


@router.post("/upload", response_model=UploadResponse)
async def upload_invoice(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    ext = get_extension(file.filename or "")
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {ext}，仅支持 {settings.ALLOWED_EXTENSIONS}",
        )

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(exist_ok=True)

    saved_path = upload_dir / (Path(file.filename).stem + "_" + str(hash(file.filename))[:8] + ext)
    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_hash = compute_file_hash(saved_path)

    existing = find_duplicate_by_hash(db, file_hash)
    if existing:
        return UploadResponse(
            message="文件重复上传",
            invoice_id=existing.id,
            is_duplicate=True,
            duplicate_of=existing.id,
            file_hash=file_hash,
        )

    db_invoice = Invoice(
        file_name=file.filename,
        file_path=str(saved_path),
        file_hash=file_hash,
        file_type=ext,
        status=InvoiceStatus.PENDING,
    )
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)

    try:
        run_extraction_pipeline(db, db_invoice)
        return UploadResponse(
            message=f"上传成功，提取状态: {db_invoice.status.value}",
            invoice_id=db_invoice.id,
            is_duplicate=(db_invoice.status == InvoiceStatus.DUPLICATE),
            file_hash=file_hash,
        )
    except Exception as e:
        db_invoice.status = InvoiceStatus.ERROR
        db.commit()
        return UploadResponse(
            message=f"上传成功但提取失败: {str(e)}",
            invoice_id=db_invoice.id,
            is_duplicate=False,
            file_hash=file_hash,
        )