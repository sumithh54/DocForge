import json
import logging
import mimetypes
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

import redis
from fastapi import FastAPI, File, Form, HTTPException, Response, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from rq import Queue

from app.config import (
    MAX_FILE_SIZE,
    REDIS_QUEUE_NAME,
    REDIS_URL,
    SUPPORTED_TOOLS,
    UPLOAD_DIR,
)
from app.models import TaskInfo, TaskStatus, TaskStatusResponse
from app.utils import (
    create_task_directory,
    generate_task_id,
    get_file_extension,
)
from app.worker import process_task

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("main")

redis_conn = redis.from_url(REDIS_URL)
q = Queue(REDIS_QUEUE_NAME, connection=redis_conn)

app = FastAPI(
    title="DocForge PDF API",
    description="A locally runnable iLovePDF-style PDF toolkit",
    version="1.0.0",
    openapi_tags=[
        {"name": "tools", "description": "List available PDF tools"},
        {"name": "tasks", "description": "Create, check, download, and manage PDF processing tasks"},
        {"name": "system", "description": "Health checks and system status"},
    ],
)

# CORS middleware — allows frontend to be served from a different origin during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=Path(__file__).parent.parent / "static"), name="static")


@app.on_event("startup")
async def startup_event():
    from app.cleanup import start_cleanup_task
    start_cleanup_task()
    logger.info("DocForge PDF API started")


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    return FileResponse(Path(__file__).parent.parent / "static" / "index.html")


@app.get("/health", tags=["system"])
async def health_check():
    """Check service and Redis connectivity."""
    from app.config import REDIS_QUEUE_NAME

    redis_ok = False
    queue_length = 0
    try:
        redis_conn.ping()
        redis_ok = True
        try:
            queue_length = q.len
        except Exception:
            queue_length = 0
    except Exception:
        redis_ok = False

    status_code = 200 if redis_ok else 503
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "healthy" if redis_ok else "unhealthy",
            "redis_connected": redis_ok,
            "queue": REDIS_QUEUE_NAME,
            "queue_length": queue_length,
        },
    )


@app.get("/api/tools", tags=["tools"])
async def list_tools():
    return {
        "tools": [
            {
                "name": t,
                "label": {
                    "merge": "Merge PDF",
                    "split": "Split PDF",
                    "compress": "Compress PDF",
                    "pdf-to-jpg": "PDF to JPG",
                    "jpg-to-pdf": "JPG to PDF",
                    "word-to-pdf": "Word to PDF",
                    "pdf-to-word": "PDF to Word",
                    "protect": "Protect & Unlock PDF",
                    "rotate": "Rotate PDF",
                    "ocr": "Make PDF Searchable (OCR)",
                }[t],
                "description": {
                    "merge": "Combine multiple PDFs into one",
                    "split": "Split by page ranges or extract individual pages",
                    "compress": "Reduce PDF file size with compression presets",
                    "pdf-to-jpg": "Convert PDF pages to JPG images",
                    "jpg-to-pdf": "Convert JPG/PNG images to PDF",
                    "word-to-pdf": "Convert DOC/DOCX to PDF",
                    "pdf-to-word": "Convert PDF to editable DOCX",
                    "protect": "Add or remove password protection",
                    "rotate": "Rotate PDF pages by 90, 180, or 270 degrees",
                    "ocr": "Add searchable text layer to scanned PDFs",
                }[t],
                "icon": {
                    "merge": "link",
                    "split": "cut",
                    "compress": "compress",
                    "pdf-to-jpg": "image",
                    "jpg-to-pdf": "file-image",
                    "word-to-pdf": "file-word",
                    "pdf-to-word": "arrow-right-left",
                    "protect": "lock",
                    "rotate": "rotate-right",
                    "ocr": "search",
                }[t],
                "color": {
                    "merge": "blue",
                    "split": "green",
                    "compress": "purple",
                    "pdf-to-jpg": "orange",
                    "jpg-to-pdf": "pink",
                    "word-to-pdf": "red",
                    "pdf-to-word": "indigo",
                    "protect": "gray",
                    "rotate": "teal",
                    "ocr": "cyan",
                }[t],
            }
            for t in SUPPORTED_TOOLS
        ]
    }


@app.post("/api/tasks/{tool_name}", status_code=status.HTTP_202_ACCEPTED, tags=["tasks"])
async def create_task(
    tool_name: str,
    files: List[UploadFile] = File(..., description="Input files"),
    options: str = Form("{}"),
):
    if tool_name not in SUPPORTED_TOOLS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported tool '{tool_name}'. Supported: {', '.join(SUPPORTED_TOOLS)}",
        )

    if not files:
        raise HTTPException(status_code=400, detail="No files provided")

    try:
        opts = json.loads(options) if options else {}
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid options JSON")

    task_id = generate_task_id()
    task_dir = create_task_directory(task_id)
    input_dir = task_dir / "input"

    saved_files: List[dict] = []
    total_size = 0

    for upload in files:
        if not upload.filename:
            continue

        ext = get_file_extension(upload.filename)
        expected_type = _get_expected_file_type(tool_name, ext)
        if expected_type:
            content_start = await upload.read(16)
            await upload.seek(0)
            if not validate_magic_bytes_content(content_start, expected_type):
                raise HTTPException(
                    status_code=415,
                    detail=f"File '{upload.filename}' has invalid content or format",
                )

        content = await upload.read()
        file_size = len(content)
        if file_size > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File '{upload.filename}' exceeds max size of {MAX_FILE_SIZE // (1024*1024)} MB",
            )
        total_size += file_size

        safe_name = f"{Path(upload.filename).stem}_{uuid.uuid4().hex[:8]}.{ext}"
        file_path = input_dir / safe_name
        with open(file_path, "wb") as f:
            f.write(content)

        saved_files.append({"filename": safe_name, "original_name": upload.filename, "size": file_size})
        await upload.close()

    _store_initial_task(task_id, tool_name, opts, saved_files, total_size)

    job = q.enqueue(process_task, task_id, tool_name, opts, saved_files, job_timeout="600")

    return {
        "task_id": task_id,
        "status": TaskStatus.QUEUED,
        "message": "Task queued successfully",
        "job_id": job.id,
    }


def validate_magic_bytes_content(content_start: bytes, expected_type: str) -> bool:
    magic_map = {
        "pdf": b"%PDF",
        "jpg": b"\xff\xd8\xff",
        "jpeg": b"\xff\xd8\xff",
        "png": b"\x89PNG",
        "docx": b"PK",
        "doc": b"\xd0\xcf\x11\xe0",
    }
    magic = magic_map.get(expected_type)
    if magic is None:
        return True
    return content_start.startswith(magic)


def _get_expected_file_type(tool_name: str, ext: str) -> Optional[str]:
    type_map = {
        "merge": "pdf",
        "split": "pdf",
        "compress": "pdf",
        "pdf-to-jpg": "pdf",
        "word-to-pdf": None,
        "pdf-to-word": "pdf",
        "protect": "pdf",
        "rotate": "pdf",
        "ocr": "pdf",
    }
    if tool_name == "jpg-to-pdf":
        if ext in ("jpg", "png"):
            return ext
        return None
    return type_map.get(tool_name)


def _store_initial_task(task_id: str, tool_name: str, options: dict, files: list, total_size: int):
    file_names = [f["original_name"] for f in files]
    redis_conn.hset(
        f"task:{task_id}",
        mapping={
            "tool": tool_name,
            "status": TaskStatus.QUEUED,
            "original_size": total_size,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "file_names": json.dumps(file_names),
            "options": json.dumps(options),
        },
    )


@app.get("/api/tasks", tags=["tasks"])
async def list_tasks(limit: int = 50):
    """List recent tasks by scanning Redis for task keys."""
    import re as _re

    pattern = "task:*"
    task_ids = []
    for key in redis_conn.scan_iter(match=pattern, count=1000):
        key_str = key.decode() if isinstance(key, bytes) else key
        task_id = key_str.replace("task:", "", 1)
        task_ids.append(task_id)
        if len(task_ids) >= limit:
            break

    # Sort by created_at descending (newest first)
    tasks = []
    for task_id in task_ids:
        data = redis_conn.hgetall(f"task:{task_id}")
        if not data:
            continue

        def _decode(v):
            return v.decode() if isinstance(v, bytes) else v

        info = {k.decode() if isinstance(k, bytes) else k: _decode(v) for k, v in data.items()}
        created_at_str = info.get("created_at", "")
        try:
            created_at = datetime.fromisoformat(created_at_str) if created_at_str else None
        except (ValueError, TypeError):
            created_at = None

        tasks.append({
            "task_id": task_id,
            "tool": info.get("tool", ""),
            "status": info.get("status", "UNKNOWN"),
            "created_at": created_at,
        })

    tasks.sort(key=lambda t: t["created_at"] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    return {"tasks": tasks, "count": len(tasks)}


@app.get("/api/tasks/{task_id}", response_model=TaskStatusResponse, tags=["tasks"])
async def get_task_status(task_id: str):
    data = redis_conn.hgetall(f"task:{task_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Task not found")

    def _decode(v):
        return v.decode() if isinstance(v, bytes) else v

    info = {k.decode() if isinstance(k, bytes) else k: _decode(v) for k, v in data.items()}

    created_at_str = info.get("created_at", "")
    completed_at_str = info.get("completed_at", "")

    return TaskStatusResponse(
        task_id=task_id,
        tool=info.get("tool", ""),
        status=info.get("status", "QUEUED"),
        original_size=int(info["original_size"]) if info.get("original_size") else None,
        output_size=int(info["output_size"]) if info.get("output_size") else None,
        output_filename=info.get("output_filename"),
        error=info.get("error"),
        created_at=datetime.fromisoformat(created_at_str) if created_at_str else datetime.now(timezone.utc),
        completed_at=datetime.fromisoformat(completed_at_str) if completed_at_str else None,
    )


@app.get("/api/tasks/{task_id}/download", tags=["tasks"])
async def download_result(task_id: str):
    data = redis_conn.hgetall(f"task:{task_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Task not found")

    def _decode(v):
        return v.decode() if isinstance(v, bytes) else v

    info = {k.decode() if isinstance(k, bytes) else k: _decode(v) for k, v in data.items()}

    status = info.get("status", "")
    if status != "COMPLETED":
        raise HTTPException(
            status_code=409,
            detail=f"Task is not completed (status: {status})",
        )

    output_filename = info.get("output_filename")
    if not output_filename:
        raise HTTPException(status_code=404, detail="No output file found")

    output_path = UPLOAD_DIR / task_id / "output" / output_filename
    if not output_path.exists():
        raise HTTPException(status_code=404, detail="Output file not found on disk")

    mime_type, _ = mimetypes.guess_type(str(output_path))
    if mime_type is None:
        mime_type = "application/octet-stream"

    return FileResponse(
        path=str(output_path),
        filename=output_filename,
        media_type=mime_type,
    )


@app.get("/api/tasks/{task_id}/info", response_model=TaskInfo, tags=["tasks"])
async def get_task_info(task_id: str):
    data = redis_conn.hgetall(f"task:{task_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Task not found")

    def _decode(v):
        return v.decode() if isinstance(v, bytes) else v

    info = {k.decode() if isinstance(k, bytes) else k: _decode(v) for k, v in data.items()}

    created_at_str = info.get("created_at", "")
    completed_at_str = info.get("completed_at", "")
    options_str = info.get("options", "{}")

    return TaskInfo(
        task_id=task_id,
        tool=info.get("tool", ""),
        status=info.get("status", "QUEUED"),
        original_size=int(info["original_size"]) if info.get("original_size") else None,
        output_size=int(info["output_size"]) if info.get("output_size") else None,
        output_filename=info.get("output_filename"),
        error=info.get("error"),
        created_at=datetime.fromisoformat(created_at_str) if created_at_str else datetime.now(timezone.utc),
        completed_at=datetime.fromisoformat(completed_at_str) if completed_at_str else None,
        options=json.loads(options_str) if options_str else None,
    )


@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
async def delete_task(task_id: str):
    """Delete a task and its associated files from disk and Redis."""
    import shutil

    # Check if task exists in Redis
    task_key = f"task:{task_id}"
    if not redis_conn.exists(task_key):
        raise HTTPException(status_code=404, detail="Task not found")

    # Remove task files from disk
    task_dir = UPLOAD_DIR / task_id
    if task_dir.exists():
        shutil.rmtree(task_dir, ignore_errors=True)

    # Remove from Redis
    redis_conn.delete(task_key)

    logger.info(f"Task {task_id} deleted")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
