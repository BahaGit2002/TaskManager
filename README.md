# Task Manager (FastAPI)

Простое асинхронное CRUD API для управления задачами на базе FastAPI, SQLAlchemy 2.0 (async), PostgreSQL и Alembic. Проект упакован в Docker и использует Poetry для управления зависимостями.

## Технологии
- FastAPI, Uvicorn
- SQLAlchemy 2.0 (async), asyncpg
- PostgreSQL, Alembic (миграции)
- Pydantic Settings (.env)
- Poetry
- Docker, Docker Compose
- Pytest, HTTPX, pytest-asyncio, pytest-cov

## Клонирование из GitHub
```bash
git clone https://github.com/BahaGit2002/TaskManager.git
# или по SSH
# git clone git@github.com:<your-username>/TaskManager.git
cd TaskManager
```

## Быстрый старт (Docker)
1. Создайте файл окружения:
   ```bash
   cp .env_example .env
   ```
2. Запустите контейнеры:
   ```bash
   docker-compose up --build -d
   ```
3. Примените миграции схемы БД:
   ```bash
   docker-compose exec web alembic upgrade head
   ```
4. Откройте API-доки: `http://localhost:8000/docs` (Swagger) или `http://localhost:8000/redoc`.

## Локальный запуск (без Docker)
Требования: Python 3.10–3.13, Poetry

Установка Poetry (если не установлен):
```bash
pip install --user poetry
# или
pip install poetry
```

1. Установите зависимости:
   ```bash
   poetry install --no-root
   ```
2. (Опционально) Активируйте виртуальное окружение Poetry:
   ```bash
   poetry shell
   ```
3. Скопируйте переменные окружения и укажите локальный `DATABASE_URL` (пример ниже):
   ```bash
   cp .env_example .env
   # пример для локального PostgreSQL:
   # DATABASE_URL=postgresql+asyncpg://youruser:yourpassword@localhost:5432/yourdb
   ```
4. Примените миграции:
   ```bash
   poetry run alembic upgrade head
   # или при активном "poetry shell":
   # alembic upgrade head
   # В Docker:
   # docker-compose exec web alembic upgrade head
   ```
5. Запустите приложение:
   ```bash
   poetry run uvicorn app.main:app --reload
   # или при активном "poetry shell":
   # uvicorn app.main:app --reload
   # В Docker (приложение поднимется/перезапустится):
   # docker-compose up -d
   ```
6. Доки: `http://127.0.0.1:8000/docs`.

## Переменные окружения (.env)
См. `.env_example`:
- `DATABASE_URL` — строка подключения SQLAlchemy (async), например `postgresql+asyncpg://USER:PASS@HOST:5432/DBNAME`
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` — используются контейнером БД в Docker

Пример из `.env_example` для Docker Compose (контейнер `db`):
```env
DATABASE_URL=postgresql+asyncpg://youruser:yourpassword@db:5432/yourdb
POSTGRES_USER=youruser
POSTGRES_PASSWORD=yourpassword
POSTGRES_DB=yourdb
```

## Миграции (Alembic)
Файлы миграций: `app/database/migrations`

Базовые команды:
```bash
# Сгенерировать новую ревизию на основе моделей
poetry run alembic revision -m "your message" --autogenerate

# Применить все миграции
poetry run alembic upgrade head

# Откатить одну миграцию
poetry run alembic downgrade -1
```
В Docker используйте `docker-compose exec web <команда>` вместо `poetry run ...`.

### Тестовые данные (сидирование через Alembic)
Вы можете добавить сид-данные прямо в миграции Alembic с помощью `op.execute(...)`.

1) Создайте пустую ревизию для сидирования:
```bash
poetry run alembic revision -m "seed tasks"
# или в Docker:
# docker-compose exec web alembic revision -m "seed tasks"
```

2) В созданном файле ревизии добавьте в `upgrade()`:
```python
from alembic import op

def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")
    op.execute(
        """
        INSERT INTO tasks (id, title, description, status)
        VALUES
          (gen_random_uuid(), 'Test title 1', 'test description 1', 'created'),
          (gen_random_uuid(), 'Test title 2', 'test description 2', 'in_progress');
        """
    )

def downgrade() -> None:
    op.execute("DELETE FROM tasks WHERE title IN ('Test title 1','Test title 2');")
```
Обратите внимание: значение статуса должно соответствовать Enum в модели: `created`, `in_progress`, `done` (используйте подчёркивание, а не пробел).

3) Примените миграцию сидирования:
```bash
poetry run alembic upgrade head
# или в Docker:
# docker-compose exec web alembic upgrade head
```

## Структура проекта
```text
app/
  api/            # Роуты FastAPI (CRUD для задач)
  config/         # Загрузка настроек из .env
  database/       # Сессия БД и миграции Alembic
  models/         # SQLAlchemy модели (Task, TaskStatus)
  repositories/   # Слой доступа к данным (CRUD)
  schemas/        # Pydantic-схемы запросов/ответов
  main.py         # Создание FastAPI-приложения и подключение роутера
```

## Эндпоинты
Базовый URL: `http://localhost:8000`

- GET `/tasks` — список задач (пагинация: `skip`, `limit`)
- GET `/tasks/{task_id}` — получить задачу по ID
- POST `/tasks` — создать задачу
- PUT `/tasks/{task_id}` — обновить задачу (title/description/status)
- DELETE `/tasks/{task_id}` — удалить задачу

Модель статуса (`status`): `created`, `in_progress`, `done`.

### Примеры запросов (cURL)
Создание:
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Test Task", "description": "Description"}'
```

Список с пагинацией:
```bash
curl "http://localhost:8000/tasks?skip=0&limit=10"
```

Обновление:
```bash
curl -X PUT http://localhost:8000/tasks/<TASK_ID> \
  -H "Content-Type: application/json" \
  -d '{"title": "New Title", "status": "in_progress"}'
```

Удаление:
```bash
curl -X DELETE http://localhost:8000/tasks/<TASK_ID>
```

## Тестирование
Тесты используют in-memory SQLite и не требуют запущенной БД.
```bash
poetry run pytest -v
# с покрытием
poetry run pytest --cov=app
```

## Полезно знать
- Авто-документация: Swagger UI — `/docs`, ReDoc — `/redoc`.
- Продакшн-сервер рекомендуется запускать через Uvicorn/Gunicorn, отключив `--reload`. 