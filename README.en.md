# InvoiceFlow

[中文](README.md) | English

A prototype that automates invoice processing for small businesses: upload PDFs / scanned images → OCR extraction → validation → duplicate detection → review dashboard → Excel/CSV export.

## Tech Stack

| Layer | Choice |
|---|---|
| API | FastAPI + Uvicorn |
| ORM | SQLAlchemy |
| Database | SQLite (switchable to PostgreSQL) |
| OCR | Tesseract 5 + pytesseract |
| PDF text extraction | pdfplumber |
| Dashboard | Streamlit |
| Export | pandas + openpyxl |
| Tests | pytest |

## Project Structure

```
PythonInvoiceProcessing/
├── app/
│   ├── api/            # FastAPI routes (upload, list, export)
│   ├── core/           # config.py, database.py
│   ├── models/         # SQLAlchemy models
│   ├── schemas/        # Pydantic models
│   ├── services/       # ocr.py / extractor.py / validator.py / dedup.py / pipeline.py
│   └── dashboard/      # Streamlit app (with i18n: 中文 / English)
├── samples/            # Sample invoices + ground_truth.json
├── scripts/            # Accuracy evaluation script
├── tests/              # pytest tests
├── uploads/            # Uploaded files (git-ignored)
├── requirements.txt
└── README.md
```

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Tesseract OCR engine (Windows)

```powershell
winget install --id UB-Mannheim.TesseractOCR -e --accept-package-agreements --accept-source-agreements
```

Default install path is `C:\Program Files\Tesseract-OCR\tesseract.exe`; the code auto-detects it.

### 3. Start the FastAPI backend

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Swagger docs: http://127.0.0.1:8000/docs

### 4. Start the Streamlit dashboard

```bash
python -m streamlit run app/dashboard/app.py --server.port 8501
```

Dashboard URL: http://localhost:8501 (use the sidebar radio to switch between 中文 / English).

## Run Tests

```bash
python -m pytest tests/ -v
```

## Accuracy Evaluation

```bash
python scripts/evaluate_accuracy.py
```

Outputs field-level accuracy / precision / recall against the annotated samples in `samples/`.

## API Summary

| Method | Path | Description |
|---|---|---|
| POST | `/api/invoices/upload` | Upload an invoice file |
| GET | `/api/invoices` | List invoices (filterable by status) |
| GET | `/api/invoices/{id}` | Invoice detail |
| GET | `/api/export/csv` | Export CSV |
| GET | `/api/export/excel` | Export Excel |
| GET | `/health` | Health check |

## Duplicate Detection

1. **File-hash dedup**: SHA-256, prevents the same file from being uploaded twice.
2. **Semantic dedup**: `(vendor + invoice_no + total_amount)` triple, prevents the same invoice being reimbursed via a different file.

## Supported Invoice Formats

- English-format invoices (`Invoice No:`, `Invoice Date:`, `Grand Total:`)
- Chinese VAT special invoices (`发票号码`, `开票日期`, `价税合计（小写）`)
- Scanned PDFs / images via Tesseract OCR
- Native PDFs via pdfplumber text layer

## Known Limitations

- OCR accuracy heavily depends on image quality; scanned images at 300 DPI or above are recommended.
- Field extraction is rule-based (regex); non-standard invoice formats may miss fields.
- Multi-currency text expressions (e.g. "EUR 47,868.00") are not yet parsed; only currency symbols (`$ € £ ¥`) are matched.