"""Tests for task CRUD endpoints."""
import io
import json

from pypdf import PdfReader, PdfWriter

from app.config import REDIS_QUEUE_NAME
from app.models import TaskStatus


def make_pdf_bytes(num_pages=2):
    """Generate a minimal valid PDF in memory."""
    writer = PdfWriter()
    for _ in range(num_pages):
        writer.add_blank_page(width=200, height=200)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()


def _upload(client, tool_name, file_tuples, options=None):
    """Helper: upload files to a tool endpoint and return the response.

    file_tuples: list of (filename, content, content_type) tuples.
    """
    opts = json.dumps(options) if options else "{}"
    files = [("files", (fn, content, ct)) for fn, content, ct in file_tuples]
    response = client.post(
        f"/api/tasks/{tool_name}",
        files=files,
        data={"options": opts},
    )
    return response


def test_create_task_merge(client, test_redis, test_upload_dir, sample_pdf_bytes):
    """Merge with 2 PDFs should return 202 and queue the task."""
    response = _upload(
        client, "merge",
        file_tuples=[
            ("test1.pdf", sample_pdf_bytes, "application/pdf"),
            ("test2.pdf", sample_pdf_bytes, "application/pdf"),
        ],
    )
    assert response.status_code == 202
    data = response.json()
    assert "task_id" in data
    assert data["status"] == TaskStatus.QUEUED.value

    # Verify task is stored in Redis
    task_data = test_redis.hgetall(f"task:{data['task_id']}")
    assert task_data[b"tool"].decode() == "merge"
    assert task_data[b"status"].decode() == "QUEUED"


def test_create_task_with_invalid_magic_bytes(client, test_redis, test_upload_dir):
    """Upload with wrong file content should be rejected with 415."""
    response = _upload(
        client, "merge",
        file_tuples=[
            ("fake1.pdf", b"NOT A PDF", "application/pdf"),
            ("fake2.pdf", b"NOT A PDF", "application/pdf"),
        ],
    )
    assert response.status_code == 415
    assert "invalid content" in response.json()["detail"].lower()


def test_create_task_unsupported_tool(client, test_redis, test_upload_dir, sample_pdf_bytes):
    """Unknown tool name should return 400."""
    response = _upload(
        client, "nonexistent-tool",
        file_tuples=[("test.pdf", sample_pdf_bytes, "application/pdf")],
    )
    assert response.status_code == 400
    assert "Unsupported tool" in response.json()["detail"]


def test_create_task_no_files(client, test_redis, test_upload_dir):
    """No files provided should return 422 (FastAPI validation)."""
    response = client.post(
        "/api/tasks/merge",
        data={"options": "{}"},
    )
    assert response.status_code == 422


def test_get_task_status(client, test_redis, test_upload_dir, sample_pdf_bytes):
    """Get task status for a created task."""
    response = _upload(
        client, "rotate",
        file_tuples=[("test.pdf", sample_pdf_bytes, "application/pdf")],
        options={"angle": 90},
    )
    assert response.status_code == 202
    task_id = response.json()["task_id"]

    status_response = client.get(f"/api/tasks/{task_id}")
    assert status_response.status_code == 200
    data = status_response.json()
    assert data["task_id"] == task_id
    assert data["tool"] == "rotate"
    assert data["status"] == TaskStatus.QUEUED.value


def test_get_task_status_not_found(client, test_redis):
    """Non-existent task should return 404."""
    response = client.get("/api/tasks/nonexistent_task_id")
    assert response.status_code == 404


def test_list_tasks_empty(client, test_redis, test_upload_dir):
    """List tasks when no tasks exist should return empty list."""
    response = client.get("/api/tasks")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 0
    assert data["tasks"] == []


def test_list_tasks_with_existing(client, test_redis, test_upload_dir, sample_pdf_bytes):
    """List tasks should return created tasks."""
    response = _upload(
        client, "rotate",
        file_tuples=[("test.pdf", sample_pdf_bytes, "application/pdf")],
        options={"angle": 180},
    )
    task_id = response.json()["task_id"]

    list_response = client.get("/api/tasks")
    assert list_response.status_code == 200
    data = list_response.json()
    assert data["count"] >= 1
    task_ids = [t["task_id"] for t in data["tasks"]]
    assert task_id in task_ids


def test_list_tasks_limit(client, test_redis, test_upload_dir, sample_pdf_bytes):
    """List tasks should respect the limit parameter."""
    # Create 3 tasks
    for _ in range(3):
        _upload(
            client, "rotate",
            file_tuples=[("test.pdf", sample_pdf_bytes, "application/pdf")],
            options={"angle": 90},
        )

    response = client.get("/api/tasks?limit=2")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2


def test_delete_task(client, test_redis, test_upload_dir, sample_pdf_bytes):
    """Delete a task should remove it from Redis and disk."""
    response = _upload(
        client, "rotate",
        file_tuples=[("test.pdf", sample_pdf_bytes, "application/pdf")],
        options={"angle": 90},
    )
    task_id = response.json()["task_id"]

    # Verify it exists
    assert test_redis.exists(f"task:{task_id}")

    del_response = client.delete(f"/api/tasks/{task_id}")
    assert del_response.status_code == 204

    # Verify it's gone from Redis
    assert not test_redis.exists(f"task:{task_id}")


def test_delete_task_not_found(client, test_redis):
    """Deleting a non-existent task should return 404."""
    response = client.delete("/api/tasks/nonexistent_task_id")
    assert response.status_code == 404


def test_get_task_info(client, test_redis, test_upload_dir, sample_pdf_bytes):
    """Get task info should include options."""
    response = _upload(
        client, "rotate",
        file_tuples=[("test.pdf", sample_pdf_bytes, "application/pdf")],
        options={"angle": 270},
    )
    task_id = response.json()["task_id"]

    info_response = client.get(f"/api/tasks/{task_id}/info")
    assert info_response.status_code == 200
    data = info_response.json()
    assert data["task_id"] == task_id
    assert data["tool"] == "rotate"
    assert data["options"] == {"angle": 270}


def test_download_not_completed(client, test_redis, test_upload_dir, sample_pdf_bytes):
    """Download should fail for a task that hasn't completed."""
    response = _upload(
        client, "rotate",
        file_tuples=[("test.pdf", sample_pdf_bytes, "application/pdf")],
        options={"angle": 90},
    )
    task_id = response.json()["task_id"]

    download_response = client.get(f"/api/tasks/{task_id}/download")
    assert download_response.status_code == 409
    assert "not completed" in download_response.json()["detail"]
