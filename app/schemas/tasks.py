import uuid
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.tasks import TaskStatus


class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None

    model_config = ConfigDict(
        from_attributes=True
    )


class TaskResponse(TaskBase):
    id: uuid.UUID
    status: TaskStatus

    model_config = ConfigDict(
        from_attributes=True
    )
