from app.services.extractor import extract_fields


SAMPLE_TEXT = """
INVOICE
Invoice No: INV-2026-0001
Vendor: Acme Corporation
Invoice Date: 2026-12-15
Due Date: 2027-01-15

Consulting Services    Qty:10  Price:150.00  Amount:1500.00
Subtotal: 2000.00
Tax (VAT 10%): 200.00
Total: 2200.00
"""


def test_extract_invoice_no():
    result = extract_fields(SAMPLE_TEXT)
    assert result["invoice_no"] == "INV-2026-0001"


def test_extract_vendor():
    result = extract_fields(SAMPLE_TEXT)
    assert result["vendor_name"] == "Acme Corporation"


def test_extract_dates():
    result = extract_fields(SAMPLE_TEXT)
    assert str(result["invoice_date"]) == "2026-12-15"
    assert str(result["due_date"]) == "2027-01-15"


def test_extract_total():
    result = extract_fields(SAMPLE_TEXT)
    assert result["total_amount"] == 2200.0


def test_extract_tax():
    result = extract_fields(SAMPLE_TEXT)
    assert result["tax_amount"] == 200.0


def test_confidence_partial():
    text = "Invoice No: INV-12345\nTotal: 100.00"
    result = extract_fields(text)
    assert result["confidence"] > 0.0
    assert result["confidence"] <= 1.0


def test_empty_text():
    result = extract_fields("")
    assert result["invoice_no"] is None
    assert result["total_amount"] is None
    assert result["confidence"] == 0.0