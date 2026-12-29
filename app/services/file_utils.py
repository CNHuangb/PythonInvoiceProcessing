import hashlib
from pathlib import Path


def compute_file_hash(file_path: str | Path) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def get_extension(file_name: str) -> str:
    return Path(file_name).suffix.lower()