from dataclasses import dataclass


@dataclass
class CreateTaskData:
    task_id: str


@dataclass
class CreateTaskResponse:
    code: int
    message: str
    data: CreateTaskData
