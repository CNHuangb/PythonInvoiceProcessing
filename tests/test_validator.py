from app.services.validator import validate_invoice


def test_valid_invoice():
    data = {
        "invoice_no": "INV-001",
        "vendor_name": "Acme",
        "invoice_date": "2026-12-15",
        "total_amount": 1000.0,
        "tax_amount": 100.0,
    }
    valid, errors = validate_invoice(data)
    assert valid is True
    assert errors == []


def test_missing_required_fields():
    data = {
        "invoice_no": None,
        "vendor_name": None,
        "invoice_date": None,
        "total_amount": None,
    }
    valid, errors = validate_invoice(data)
    assert valid is False
    assert len(errors) == 4


def test_negative_total():
    data = {
        "invoice_no": "INV-002",
        "vendor_name": "Acme",
        "invoice_date": "2026-12-15",
        "total_amount": -50.0,
    }
    valid, errors = validate_invoice(data)
    assert valid is False
    assert any("总金额" in e for e in errors)


def test_tax_greater_than_total():
    data = {
        "invoice_no": "INV-003",
        "vendor_name": "Acme",
        "invoice_date": "2026-12-15",
        "total_amount": 100.0,
        "tax_amount": 200.0,
    }
    valid, errors = validate_invoice(data)
    assert valid is False
    assert any("税额" in e for e in errors)