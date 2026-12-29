from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel


class LineItemBase(BaseModel):
    description: Optional[str] = None
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    amount: Optional[float] = None


class LineItemOut(LineItemBase):
    id: int

    class Config:
        from_attributes = True


class InvoiceBase(BaseModel):
    invoice_no: Optional[str] = None
    vendor_name: Optional[str] = None
    invoice_date: Optional[date] = None
    due_date: Optional[date] = None
    total_amount: Optional[float] = None
    tax_amount: Optional[float] = None
    currency: str = "CNY"


class InvoiceCreate(InvoiceBase):
    file_name: str
    file_path: str
    file_hash: str
    file_type: str


class InvoiceOut(InvoiceBase):
    id: int
    file_name: str
    file_hash: str
    status: str
    confidence: float
    raw_text: Optional[str] = None
    created_at: datetime
    line_items: List[LineItemOut] = []

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    message: str
    invoice_id: Optional[int] = None
    is_duplicate: bool = False
    duplicate_of: Optional[int] = None
    file_hash: str