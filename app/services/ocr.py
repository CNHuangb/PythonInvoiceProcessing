from pathlib import Path
import pdfplumber
import pytesseract
from PIL import Image

from app.core.config import settings

pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD


def extract_text_from_pdf(file_path: str) -> str:
    text_parts = []
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def extract_text_from_image(file_path: str) -> str:
    img = Image.open(file_path)
    return pytesseract.image_to_string(img, lang="eng")


def extract_text(file_path: str, file_type: str) -> str:
    ext = file_type.lower()
    try:
        if ext == ".pdf":
            text = extract_text_from_pdf(file_path)
            if text.strip():
                return text
            img_path = Path(file_path).with_suffix(".png")
            return extract_text_from_image(str(img_path)) if img_path.exists() else ""
        elif ext in {".png", ".jpg", ".jpeg", ".tiff", ".bmp"}:
            return extract_text_from_image(file_path)
    except Exception as e:
        return f"[OCR_ERROR] {e}"
    return ""