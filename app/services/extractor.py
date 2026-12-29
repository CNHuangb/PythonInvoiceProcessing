import re
from datetime import datetime
from typing import Optional, Dict, Any


INVOICE_NO_PATTERNS = [
    r"(?:invoice\s*no\.?|invoice\s*number|发票号码?|发票号|编号)\s*[:：]?\s*([A-Z0-9\-]{5,})",
]

INVOICE_DATE_PATTERNS = [
    r"(?:invoice\s*date|开票日期|发票日期|日期)\s*[:：]\s*(\d{4}年\d{1,2}月\d{1,2}日)",
    r"(?:invoice\s*date|开票日期|发票日期|日期)\s*[:：]\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2})",
]

DUE_DATE_PATTERNS = [
    r"(?:due\s*date|due\s*by|到期日)\s*[:：]\s*(\d{4}年\d{1,2}月\d{1,2}日)",
    r"(?:due\s*date|due\s*by|到期日)\s*[:：]\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2})",
    r"(?:due\s*date|due\s*by|到期日)\s*[:：]\s*(\d{8})",
]

GENERIC_DATE_PATTERNS = [
    r"(\d{4}年\d{1,2}月\d{1,2}日)",
    r"(\d{4}[-/]\d{1,2}[-/]\d{1,2})",
]

AMOUNT_PATTERNS = [
    r"价税合计[^\n]*?小写[)）]\s*[¥$€£]?\s*([\d,]+\.\d{2})",
    r"(?:grand\s*total|total\s*due|total\s*amount)\s*[:：]?\s*[¥$€£]?\s*([\d,]+\.\d{2})",
    r"(?<!sub)(?<!sub\s)total\s*[:：]?\s*[¥$€£]?\s*([\d,]+\.\d{2})",
    r"合\s*计\s*[¥$€£]?\s*[\d,]+\.\d{2}\s*[¥$€£]?\s*([\d,]+\.\d{2})",
    r"[¥$€£]\s*([\d,]+\.\d{2})",
]

TAX_PATTERNS = [
    r"(?:tax\s*(?:amount|total)?|vat\s*amount|gst\s*amount|税\s*额)\s*(?:\([^)]*\))?\s*[:：]?\s*[¥$€£]?\s*([\d,]+\.\d{2})",
    r"(?:tax|vat|gst)\s*(?:\([^)]*\))?\s*[:：]?\s*[¥$€£]?\s*([\d,]+\.\d{2})",
]

VENDOR_PATTERNS = [
    r"销\s*名称\s*[:：]\s*([^\s购]+(?:（[^）]*）|[^购\n])*)",
    r"(?:seller|销售方)\s*[:：]\s*(.+)",
    r"(?:vendor|from|company|供应商)\s*[:：]\s*(.+)",
]


def _first_match(text: str, patterns: list[str]) -> Optional[str]:
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None


def _parse_date(raw: str) -> Optional[datetime]:
    for fmt in ("%Y年%m月%d日", "%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


def _parse_amount(raw: str) -> Optional[float]:
    try:
        return float(raw.replace(",", ""))
    except (ValueError, AttributeError):
        return None


def _extract_tax_from_chinese_invoice(raw_text: str) -> Optional[float]:
    m = re.search(r"合\s*计\s*[¥$€£]?\s*([\d,]+\.\d{2})\s*[¥$€£]?\s*([\d,]+\.\d{2})", raw_text)
    if m:
        return _parse_amount(m.group(2))
    return None


def extract_fields(raw_text: str) -> Dict[str, Any]:
    result = {
        "invoice_no": None,
        "vendor_name": None,
        "invoice_date": None,
        "due_date": None,
        "total_amount": None,
        "tax_amount": None,
        "currency": "USD",
        "confidence": 0.0,
    }
    if not raw_text:
        return result

    hits = 0

    inv_no = _first_match(raw_text, INVOICE_NO_PATTERNS)
    if inv_no:
        result["invoice_no"] = inv_no
        hits += 1

    vendor = _first_match(raw_text, VENDOR_PATTERNS)
    if vendor:
        result["vendor_name"] = vendor[:128]
        hits += 1

    inv_date_raw = _first_match(raw_text, INVOICE_DATE_PATTERNS)
    if inv_date_raw:
        parsed = _parse_date(inv_date_raw)
        if parsed:
            result["invoice_date"] = parsed.date()
            hits += 1

    due_date_raw = _first_match(raw_text, DUE_DATE_PATTERNS)
    if due_date_raw:
        parsed = _parse_date(due_date_raw)
        if parsed:
            result["due_date"] = parsed.date()

    if result["invoice_date"] is None:
        generic_date = _first_match(raw_text, GENERIC_DATE_PATTERNS)
        if generic_date:
            parsed = _parse_date(generic_date)
            if parsed:
                result["invoice_date"] = parsed.date()
                hits += 1

    total_raw = _first_match(raw_text, AMOUNT_PATTERNS)
    if total_raw:
        amt = _parse_amount(total_raw)
        if amt is not None:
            result["total_amount"] = amt
            hits += 1

    tax_raw = _first_match(raw_text, TAX_PATTERNS)
    tax_val = _parse_amount(tax_raw) if tax_raw else None
    if tax_val is None or tax_val == result["total_amount"]:
        tax_val = _extract_tax_from_chinese_invoice(raw_text)
    if tax_val is not None:
        result["tax_amount"] = tax_val
        hits += 1

    currency_match = re.search(r"[¥$€£]", raw_text)
    if currency_match:
        sym = currency_match.group(0)
        result["currency"] = {"$": "USD", "€": "EUR", "£": "GBP", "¥": "CNY"}.get(sym, "USD")

    result["confidence"] = round(hits / 5.0, 2)
    return result