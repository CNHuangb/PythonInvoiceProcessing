import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


class Settings:
    DB_URL = f"sqlite:///{BASE_DIR / 'invoiceflow.db'}"
    UPLOAD_DIR = str(UPLOAD_DIR)
    MAX_UPLOAD_SIZE = 10 * 1024 * 1024
    ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".bmp"}
    TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


settings = Settings()