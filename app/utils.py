import uuid
from datetime import datetime
from pathlib import Path

from app.config import MAGIC_BYTES, MAX_FILE_SIZE, UPLOAD_DIR


def generate_task_id() -> str:
    return uuid.uuid4().hex[:12]


def create_task_directory(task_id: str) -> Path:
    task_dir = UPLOAD_DIR / task_id
    task_dir.mkdir(parents=True, exist_ok=True)
    (task_dir / "input").mkdir(exist_ok=True)
    (task_dir / "output").mkdir(exist_ok=True)
    return task_dir


def validate_file_size(file_path: Path) -> bool:
    return file_path.stat().st_size <= MAX_FILE_SIZE


def get_file_type(file_path: Path) -> str:
    ext = file_path.suffix.lower().lstrip(".")
    if ext in ("jpg", "jpeg"):
        ext = "jpg"
    return ext


def validate_magic_bytes(file_path: Path, expected_type: str) -> bool:
    if expected_type not in MAGIC_BYTES:
        return True

    magic = MAGIC_BYTES[expected_type]
    try:
        with open(file_path, "rb") as f:
            header = f.read(len(magic))
        return header.startswith(magic)
    except (IOError, OSError):
        return False


def get_file_extension(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext.startswith("."):
        ext = ext[1:]
    if ext in ("jpg", "jpeg"):
        ext = "jpg"
    return ext


def format_file_size(size_bytes: int) -> str:
    if size_bytes == 0:
        return "0 B"
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"
