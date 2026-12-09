import asyncio
import logging
import shutil
import time
from pathlib import Path
from typing import Optional

from app.config import (
    CLEANUP_INTERVAL_SECONDS,
    CLEANUP_MAX_AGE_SECONDS,
    UPLOAD_DIR,
)

logger = logging.getLogger("cleanup")

_cleanup_task: Optional[asyncio.Task] = None


def run_cleanup() -> int:
    if not UPLOAD_DIR.exists():
        return 0

    now = time.time()
    deleted_count = 0

    for task_dir in UPLOAD_DIR.iterdir():
        if not task_dir.is_dir():
            continue

        try:
            mtime = task_dir.stat().st_mtime
            age = now - mtime
            if age > CLEANUP_MAX_AGE_SECONDS:
                shutil.rmtree(task_dir, ignore_errors=True)
                deleted_count += 1
                logger.info(
                    f"Cleaned up task directory {task_dir.name} "
                    f"(age: {age:.0f}s)"
                )
        except (OSError, IOError) as e:
            logger.warning(f"Failed to check/clean {task_dir}: {e}")

    if deleted_count > 0:
        logger.info(f"Cleanup complete: removed {deleted_count} directories")
    return deleted_count


async def cleanup_loop() -> None:
    logger.info(
        f"Cleanup sweeper started (interval={CLEANUP_INTERVAL_SECONDS}s, "
        f"max_age={CLEANUP_MAX_AGE_SECONDS}s)"
    )
    while True:
        try:
            run_cleanup()
        except Exception as e:
            logger.error(f"Cleanup error: {e}", exc_info=True)
        await asyncio.sleep(CLEANUP_INTERVAL_SECONDS)


def start_cleanup_task() -> asyncio.Task:
    global _cleanup_task
    if _cleanup_task is None or _cleanup_task.done():
        _cleanup_task = asyncio.create_task(cleanup_loop())
    return _cleanup_task
