import io
import pandas as pd
from sqlalchemy.orm import Session
from app.models.invoice import Invoice


COLUMN_MAP = {
    "zh": {
        "id": "ID",
        "invoice_no": "发票号",
        "vendor_name": "供应商",
        "invoice_date": "发票日期",
        "due_date": "到期日期",
        "total_amount": "总金额",
        "tax_amount": "税额",
        "currency": "币种",
        "status": "状态",
        "confidence": "置信度",
        "file_name": "文件名",
        "created_at": "上传时间",
    },
    "en": {
        "id": "ID",
        "invoice_no": "Invoice No",
        "vendor_name": "Vendor",
        "invoice_date": "Invoice Date",
        "due_date": "Due Date",
        "total_amount": "Total Amount",
        "tax_amount": "Tax Amount",
        "currency": "Currency",
        "status": "Status",
        "confidence": "Confidence",
        "file_name": "File Name",
        "created_at": "Uploaded At",
    },
}


def invoices_to_dataframe(db: Session, status: str | None = None) -> pd.DataFrame:
    query = db.query(Invoice)
    if status:
        query = query.filter(Invoice.status == status)
    invoices = query.order_by(Invoice.created_at.desc()).all()

    rows = []
    for inv in invoices:
        rows.append({
            "id": inv.id,
            "invoice_no": inv.invoice_no,
            "vendor_name": inv.vendor_name,
            "invoice_date": inv.invoice_date.isoformat() if inv.invoice_date else None,
            "due_date": inv.due_date.isoformat() if inv.due_date else None,
            "total_amount": inv.total_amount,
            "tax_amount": inv.tax_amount,
            "currency": inv.currency,
            "status": inv.status.value if inv.status else None,
            "confidence": inv.confidence,
            "file_name": inv.file_name,
            "created_at": inv.created_at.isoformat() if inv.created_at else None,
        })
    return pd.DataFrame(rows)


def rename_for_display(df: pd.DataFrame, lang: str = "zh") -> pd.DataFrame:
    mapping = COLUMN_MAP.get(lang, COLUMN_MAP["zh"])
    return df.rename(columns=mapping)


def export_to_csv(df: pd.DataFrame, lang: str = "zh") -> bytes:
    display_df = rename_for_display(df, lang)
    buffer = io.StringIO()
    display_df.to_csv(buffer, index=False, encoding="utf-8-sig")
    return buffer.getvalue().encode("utf-8-sig")


def export_to_excel(df: pd.DataFrame, lang: str = "zh") -> bytes:
    display_df = rename_for_display(df, lang)
    buffer = io.BytesIO()
    sheet_name = "Invoices" if lang == "en" else "发票数据"
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        display_df.to_excel(writer, index=False, sheet_name=sheet_name)
    return buffer.getvalue()