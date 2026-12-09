"""Shared test fixtures for DocForge PDF tests."""
import io
import os
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Set test environment variables BEFORE importing the app, so that
# config.py picks up the test Redis database and queue name.
os.environ["REDIS_URL"] = "redis://localhost:6379/1"
os.environ["REDIS_QUEUE_NAME"] = "test_docforge"
os.environ["UPLOAD_DIR"] = "/tmp/docforge_test"
os.environ["MAX_FILE_SIZE"] = "52428800"
os.environ["CLEANUP_INTERVAL"] = "600"
os.environ["CLEANUP_MAX_AGE"] = "3600"

from app.main import app, redis_conn, q  # noqa: E402
from app.config import UPLOAD_DIR  # noqa: E402


@pytest.fixture
def client():
    """FastAPI test client."""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def test_redis():
    """Provide the test Redis connection and flush it after each test."""
    redis_conn.flushdb()
    yield redis_conn
    redis_conn.flushdb()


@pytest.fixture
def test_upload_dir():
    """Clean upload directory before and after each test."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    yield UPLOAD_DIR
    # Clean up all task directories
    for item in UPLOAD_DIR.iterdir():
        if item.is_dir():
            shutil.rmtree(item, ignore_errors=True)


@pytest.fixture
def sample_pdf_bytes():
    """Generate a minimal valid PDF file in memory."""
    from pypdf import PdfWriter

    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.add_blank_page(width=200, height=200)

    buf = io.BytesIO()
    writer.write(buf)
    buf.seek(0)
    return buf.getvalue()


@pytest.fixture
def sample_pdf_file(sample_pdf_bytes):
    """Create a temporary PDF file on disk."""
    import tempfile

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        f.write(sample_pdf_bytes)
        f.flush()
        path = Path(f.name)
    yield path
    path.unlink(missing_ok=True)


@pytest.fixture
def sample_jpg_bytes():
    """Generate a minimal valid JPEG file in memory."""
    from PIL import Image

    img = Image.new("RGB", (100, 100), color="red")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf.getvalue()


@pytest.fixture
def sample_png_bytes():
    """Generate a minimal valid PNG file in memory."""
    from PIL import Image

    img = Image.new("RGB", (100, 100), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.getvalue()
