from sqlalchemy.orm import Session

from app.models.invoice import Invoice, InvoiceStatus
from app.services.ocr import extract_text
from app.services.extractor import extract_fields
from app.services.validator import validate_invoice
from app.services.deduplication import find_duplicate_by_semantics


def run_extraction_pipeline(db: Session, invoice: Invoice) -> Invoice:
    raw_text = extract_text(invoice.file_path, invoice.file_type)
    invoice.raw_text = raw_text

    fields = extract_fields(raw_text)
    invoice.invoice_no = fields["invoice_no"]
    invoice.vendor_name = fields["vendor_name"]
    invoice.invoice_date = fields["invoice_date"]
    invoice.due_date = fields["due_date"]
    invoice.total_amount = fields["total_amount"]
    invoice.tax_amount = fields["tax_amount"]
    invoice.currency = fields["currency"]
    invoice.confidence = fields["confidence"]

    valid, errors = validate_invoice(fields)

    dup = find_duplicate_by_semantics(
        db,
        vendor_name=invoice.vendor_name,
        invoice_no=invoice.invoice_no,
        total_amount=invoice.total_amount,
    )

    if dup:
        invoice.status = InvoiceStatus.DUPLICATE
    elif valid:
        invoice.status = InvoiceStatus.VALID
    else:
        invoice.status = InvoiceStatus.ERROR

    db.commit()
    db.refresh(invoice)
    return invoice