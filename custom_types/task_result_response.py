from dataclasses import dataclass, field
from typing import Optional


@dataclass
class VideoItem:
    id: str
    url: str
    duration: Optional[str] = None


@dataclass
class TaskResult:
    videos: list[VideoItem] = field(default_factory=list)


@dataclass
class TaskData:
    task_id: str
    task_status: str
    task_status_msg: Optional[str] = None
    task_result: Optional[TaskResult] = None


@dataclass
class TaskResultResponse:
    code: int
    message: str
    data: TaskData
