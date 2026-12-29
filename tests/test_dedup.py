from datetime import date
from app.models.invoice import Invoice, InvoiceStatus
from app.services.deduplication import find_duplicate_by_hash, find_duplicate_by_semantics


def _make_invoice(**kwargs):
    defaults = dict(
        file_name="test.png",
        file_path="/tmp/test.png",
        file_hash="abc123",
        file_type=".png",
        status=InvoiceStatus.VALID,
        invoice_no="INV-001",
        vendor_name="Acme",
        invoice_date=date(2026, 12, 15),
        total_amount=1000.0,
    )
    defaults.update(kwargs)
    return Invoice(**defaults)


def test_find_duplicate_by_hash(db_session):
    inv = _make_invoice(file_hash="hash_xyz")
    db_session.add(inv)
    db_session.commit()

    found = find_duplicate_by_hash(db_session, "hash_xyz")
    assert found is not None
    assert found.id == inv.id


def test_no_duplicate_by_hash(db_session):
    found = find_duplicate_by_hash(db_session, "nonexistent_hash")
    assert found is None


def test_find_semantic_duplicate(db_session):
    inv = _make_invoice(
        file_hash="file1",
        invoice_no="INV-2026-0001",
        vendor_name="Acme Corp",
        total_amount=2200.0,
    )
    db_session.add(inv)
    db_session.commit()

    found = find_duplicate_by_semantics(db_session, "Acme Corp", "INV-2026-0001", 2200.0)
    assert found is not None
    assert found.id == inv.id


def test_semantic_dup_missing_fields(db_session):
    found = find_duplicate_by_semantics(db_session, None, "INV-001", 1000.0)
    assert found is None