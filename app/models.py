from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    QUEUED = "QUEUED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class TaskInfo(BaseModel):
    task_id: str
    tool: str
    status: TaskStatus
    original_size: Optional[int] = None
    output_size: Optional[int] = None
    output_filename: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    options: Optional[dict] = None


class TaskCreateResponse(BaseModel):
    task_id: str
    status: TaskStatus = TaskStatus.QUEUED
    message: str = "Task queued successfully"


class TaskStatusResponse(BaseModel):
    task_id: str
    tool: str
    status: TaskStatus
    original_size: Optional[int] = None
    output_size: Optional[int] = None
    output_filename: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class ErrorResponse(BaseModel):
    detail: str
