import uuid
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tasks import TaskStatus
from app.repositories.tasks import TasksRepository
from app.schemas.tasks import TaskCreate, TaskUpdate


@pytest.mark.asyncio
async def test_create_task(async_session: AsyncSession):
    repo = TasksRepository(async_session)
    task_data = TaskCreate(title="Test Task", description="Task desc")

    task = await repo.create_task(task_data)

    assert task.id is not None
    assert task.title == "Test Task"
    assert task.description == "Task desc"
    assert task.status == TaskStatus.created


@pytest.mark.asyncio
async def test_get_task_by_id(async_session: AsyncSession):
    repo = TasksRepository(async_session)
    task_data = TaskCreate(title="Get Task", description="Desc")
    created_task = await repo.create_task(task_data)

    task = await repo.get_task_by_id(created_task.id)
    assert task is not None
    assert task.id == created_task.id


@pytest.mark.asyncio
async def test_get_task_by_id_not_found(async_session: AsyncSession):
    repo = TasksRepository(async_session)
    fake_id = uuid.uuid4()
    task = await repo.get_task_by_id(fake_id)
    assert task is None


@pytest.mark.asyncio
async def test_get_tasks(async_session: AsyncSession):
    repo = TasksRepository(async_session)
    await repo.create_task(TaskCreate(title="Task1", description="Desc1"))
    await repo.create_task(TaskCreate(title="Task2", description="Desc2"))

    tasks = await repo.get_tasks()
    assert len(tasks) >= 2
    titles = [t.title for t in tasks]
    assert "Task1" in titles
    assert "Task2" in titles


@pytest.mark.asyncio
async def test_update_task(async_session: AsyncSession):
    repo = TasksRepository(async_session)
    task = await repo.create_task(
        TaskCreate(title="Old", description="Old desc")
    )

    update_data = TaskUpdate(
        title="New", description="New desc", status=TaskStatus.in_progress
    )
    updated_task = await repo.update_task(task.id, update_data)

    assert updated_task.title == "New"
    assert updated_task.description == "New desc"
    assert updated_task.status == TaskStatus.in_progress


@pytest.mark.asyncio
async def test_update_task_not_found(async_session: AsyncSession):
    repo = TasksRepository(async_session)
    fake_id = uuid.uuid4()
    update_data = TaskUpdate(title="New")
    updated_task = await repo.update_task(fake_id, update_data)
    assert updated_task is None


@pytest.mark.asyncio
async def test_delete_task(async_session: AsyncSession):
    repo = TasksRepository(async_session)
    task = await repo.create_task(
        TaskCreate(title="To Delete", description="Desc")
    )

    deleted_task = await repo.delete_task(task.id)
    assert deleted_task.id == task.id

    task_none = await repo.get_task_by_id(task.id)
    assert task_none is None


@pytest.mark.asyncio
async def test_delete_task_not_found(async_session: AsyncSession):
    repo = TasksRepository(async_session)
    fake_id = uuid.uuid4()
    deleted_task = await repo.delete_task(fake_id)
    assert deleted_task is None
