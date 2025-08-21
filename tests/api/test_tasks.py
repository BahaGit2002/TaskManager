import uuid
import pytest
from httpx import AsyncClient

from app.models.tasks import TaskStatus


@pytest.mark.asyncio
async def test_create_task(client: AsyncClient):
    task_data = {"title": "Test Task", "description": "Description"}
    response = await client.post("/tasks", json=task_data)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == task_data["title"]
    assert data["description"] == task_data["description"]
    assert data["status"] == TaskStatus.created
    assert "id" in data


@pytest.mark.asyncio
async def test_get_task(client: AsyncClient):
    task_data = {"title": "Get Task", "description": "Desc"}
    create_resp = await client.post("/tasks", json=task_data)
    task_id = create_resp.json()["id"]

    response = await client.get(f"/tasks/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == task_data["title"]


@pytest.mark.asyncio
async def test_get_task_not_found(client: AsyncClient):
    fake_id = str(uuid.uuid4())
    response = await client.get(f"/tasks/{fake_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


@pytest.mark.asyncio
async def test_get_tasks_with_pagination(client: AsyncClient):
    for i in range(5):
        await client.post(
            "/tasks", json={"title": f"Task {i}", "description": "Desc"}
        )

    response = await client.get("/tasks?skip=0&limit=3")
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) <= 3


@pytest.mark.asyncio
async def test_update_task(client: AsyncClient):
    task_data = {"title": "Old Task", "description": "Old desc"}
    create_resp = await client.post("/tasks", json=task_data)
    task_id = create_resp.json()["id"]

    update_data = {
        "title": "New Task", "description": "New desc",
        "status": TaskStatus.in_progress
    }
    response = await client.put(f"/tasks/{task_id}", json=update_data)

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "New Task"
    assert data["description"] == "New desc"
    assert data["status"] == TaskStatus.in_progress


@pytest.mark.asyncio
async def test_update_task_not_found(client: AsyncClient):
    fake_id = str(uuid.uuid4())
    update_data = {"title": "Update", "status": TaskStatus.done}
    response = await client.put(f"/tasks/{fake_id}", json=update_data)
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


@pytest.mark.asyncio
async def test_delete_task(client: AsyncClient):
    task_data = {"title": "Delete Task", "description": "Desc"}
    create_resp = await client.post("/tasks", json=task_data)
    task_id = create_resp.json()["id"]

    response = await client.delete(f"/tasks/{task_id}")
    assert response.status_code == 204

    get_resp = await client.get(f"/tasks/{task_id}")
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_task_not_found(client: AsyncClient):
    fake_id = str(uuid.uuid4())
    response = await client.delete(f"/tasks/{fake_id}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"
