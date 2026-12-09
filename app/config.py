import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = Path(os.environ.get("UPLOAD_DIR", "/tmp/docforge"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = int(os.environ.get("MAX_FILE_SIZE", 50 * 1024 * 1024))
CLEANUP_INTERVAL_SECONDS = int(os.environ.get("CLEANUP_INTERVAL", 600))
CLEANUP_MAX_AGE_SECONDS = int(os.environ.get("CLEANUP_MAX_AGE", 3600))

REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
REDIS_QUEUE_NAME = os.environ.get("REDIS_QUEUE_NAME", "docforge")

SUPPORTED_TOOLS = [
    "merge",
    "split",
    "compress",
    "pdf-to-jpg",
    "jpg-to-pdf",
    "word-to-pdf",
    "pdf-to-word",
    "protect",
    "rotate",
    "ocr",
]

MAGIC_BYTES = {
    "pdf": b"%PDF",
    "jpg": b"\xff\xd8\xff",
    "png": b"\x89PNG",
    "docx": b"PK",
    "doc": b"\xd0\xcf\x11\xe0",
}
