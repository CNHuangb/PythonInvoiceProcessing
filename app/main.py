from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import init_db
from app.api import upload, invoice, export

app = FastAPI(title="InvoiceFlow API", version="0.2.0 (M3)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


app.include_router(upload.router)
app.include_router(invoice.router)
app.include_router(export.router)


@app.get("/health")
def health():
    return {"status": "ok", "version": "0.2.0"}