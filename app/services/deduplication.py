from sqlalchemy.orm import Session
from app.models.invoice import Invoice


def find_duplicate_by_hash(db: Session, file_hash: str) -> Invoice | None:
    return db.query(Invoice).filter(Invoice.file_hash == file_hash).first()


def find_duplicate_by_semantics(
    db: Session,
    vendor_name: str | None,
    invoice_no: str | None,
    total_amount: float | None,
) -> Invoice | None:
    if not vendor_name or not invoice_no or total_amount is None:
        return None
    return (
        db.query(Invoice)
        .filter(
            Invoice.vendor_name == vendor_name,
            Invoice.invoice_no == invoice_no,
            Invoice.total_amount == total_amount,
        )
        .first()
    )