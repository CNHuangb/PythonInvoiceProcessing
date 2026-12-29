from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.export import invoices_to_dataframe, export_to_csv, export_to_excel

router = APIRouter(prefix="/api/export", tags=["export"])


@router.get("/csv")
def export_csv(
    status: str | None = Query(None),
    db: Session = Depends(get_db),
):
    df = invoices_to_dataframe(db, status)
    content = export_to_csv(df)
    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=invoices.csv"},
    )


@router.get("/excel")
def export_excel(
    status: str | None = Query(None),
    db: Session = Depends(get_db),
):
    df = invoices_to_dataframe(db, status)
    content = export_to_excel(df)
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=invoices.xlsx"},
    )