from typing import Tuple, List, Any


def validate_invoice(data: dict[str, Any]) -> Tuple[bool, List[str]]:
    errors = []

    if not data.get("invoice_no"):
        errors.append("缺少发票号")

    if not data.get("vendor_name"):
        errors.append("缺少供应商名称")

    if not data.get("invoice_date"):
        errors.append("缺少发票日期")

    total = data.get("total_amount")
    if total is None:
        errors.append("缺少总金额")
    elif total <= 0:
        errors.append("总金额必须大于 0")

    tax = data.get("tax_amount")
    if tax is not None and total is not None and tax > total:
        errors.append("税额大于总金额，数据异常")

    return (len(errors) == 0, errors)