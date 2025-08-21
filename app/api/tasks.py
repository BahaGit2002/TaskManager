import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.database import get_db
from app.repositories.tasks import TasksRepository
from app.schemas.tasks import TaskResponse, TaskCreate, TaskUpdate

router = APIRouter()


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    task = await TasksRepository(db).get_task_by_id(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.get("/tasks", response_model=list[TaskResponse])
async def get_tasks(
    skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)
):
    tasks = await TasksRepository(db).get_tasks(skip, limit)
    return tasks


@router.post("/tasks", response_model=TaskResponse, status_code=201)
async def create_task(task: TaskCreate, db: AsyncSession = Depends(get_db)):
    task_repo = TasksRepository(db)
    new_task = await task_repo.create_task(task)
    return new_task


@router.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: uuid.UUID, task: TaskUpdate, db: AsyncSession = Depends(get_db)
):
    task_repo = TasksRepository(db)
    updated_task = await task_repo.update_task(task_id, task)
    if updated_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return updated_task


@router.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    task_repo = TasksRepository(db)
    task = await task_repo.delete_task(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return
