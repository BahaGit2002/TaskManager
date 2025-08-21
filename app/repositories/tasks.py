import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tasks import Task
from app.schemas.tasks import TaskCreate, TaskUpdate


class TasksRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_task_by_id(self, task_id: uuid.UUID) -> Task | None:
        result = await self.db.execute(select(Task).filter(Task.id == task_id))
        return result.scalar_one_or_none()

    async def get_tasks(self, skip: int = 0, limit: int = 10) -> list[Task]:
        query = select(Task).offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def create_task(self, task: TaskCreate) -> Task:
        task = Task(**task.model_dump())
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def update_task(
        self, task_id: uuid.UUID, task_update: TaskUpdate
    ) -> Task | None:
        task = await self.get_task_by_id(task_id)
        if task is None:
            return None
        update_data = task_update.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(task, key, value)

        await self.db.commit()
        await self.db.refresh(task)
        return task

    async def delete_task(self, task_id: uuid.UUID) -> Task | None:
        task = await self.get_task_by_id(task_id)
        if not task:
            return None
        await self.db.delete(task)
        await self.db.commit()
        return task
