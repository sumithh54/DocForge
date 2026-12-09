import logging
from datetime import datetime, timezone

import redis
from rq import Worker

from app.config import REDIS_QUEUE_NAME, REDIS_URL, UPLOAD_DIR
from app.converters import get_converter
from app.converters.base import ConversionError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("worker")


_redis_conn = None


def _get_redis():
    """Return a process-wide Redis connection (created lazily, reused)."""
    global _redis_conn
    if _redis_conn is None:
        _redis_conn = redis.from_url(REDIS_URL)
    return _redis_conn


def _store_task_info(task_id: str, data: dict) -> None:
    conn = _get_redis()
    conn.hset(f"task:{task_id}", mapping={k: str(v) for k, v in data.items()})


def process_task(task_id: str, tool_name: str, options: dict, file_info: list) -> None:
    task_dir = UPLOAD_DIR / task_id
    input_dir = task_dir / "input"
    output_dir = task_dir / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    logger.info(f"Worker picked up task {task_id} for tool '{tool_name}'")

    _store_task_info(task_id, {
        "status": "PROCESSING",
        "started_at": datetime.now(timezone.utc).isoformat(),
    })

    try:
        converter = get_converter(tool_name)

        input_paths = []
        original_size = 0
        for fi in file_info:
            path = input_dir / fi["filename"]
            if not path.exists():
                raise ConversionError(f"Input file not found: {fi['filename']}")
            input_paths.append(path)
            original_size += fi["size"]

        converter.validate_options(options)

        output_ext = _get_output_extension(tool_name, options)
        output_filename = f"result.{output_ext}"
        output_path = output_dir / output_filename

        result_path = converter.process(input_paths, output_path, options)

        output_size = result_path.stat().st_size
        _store_task_info(task_id, {
            "status": "COMPLETED",
            "output_size": output_size,
            "output_filename": output_filename,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })

        logger.info(f"Task {task_id} completed: {output_path} ({output_size} bytes)")

    except ConversionError as e:
        logger.error(f"Task {task_id} failed (conversion error): {e}")
        _store_task_info(task_id, {
            "status": "FAILED",
            "error": str(e),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })
    except Exception as e:
        logger.exception(f"Task {task_id} failed (unexpected error): {e}")
        _store_task_info(task_id, {
            "status": "FAILED",
            "error": f"Unexpected error: {str(e)}",
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })


def _get_output_extension(tool_name: str, options: dict) -> str:
    if tool_name in ("merge", "split", "compress", "word-to-pdf", "rotate", "ocr"):
        if tool_name == "split" and options.get("mode") == "individual":
            return "zip"
        return "pdf"
    elif tool_name == "pdf-to-jpg":
        return "zip"
    elif tool_name == "pdf-to-word":
        return "docx"
    elif tool_name == "jpg-to-pdf":
        return "pdf"
    elif tool_name == "protect":
        return "pdf"
    return "bin"


if __name__ == "__main__":
    conn = _get_redis()
    worker = Worker([REDIS_QUEUE_NAME], connection=conn)
    worker.work()
