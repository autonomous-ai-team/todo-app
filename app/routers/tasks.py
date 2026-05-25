import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.models import Task
from app.repository import task_repo

router = APIRouter(prefix="/tasks", tags=["tasks"])


# ---------- Request schemas ----------

class CreateTaskRequest(BaseModel):
    title: str


class UpdateTaskRequest(BaseModel):
    completed: bool


# ---------- Helpers ----------

def _validate_id(task_id: str) -> None:
    try:
        uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID format")


# ---------- Endpoints ----------

@router.get("", status_code=200)
def list_tasks():
    """Return all tasks."""
    return task_repo.get_all()


@router.post("", status_code=201)
def create_task(body: CreateTaskRequest):
    """Create a new task."""
    if not body.title or not body.title.strip():
        raise HTTPException(status_code=400, detail="title must not be empty")

    task = Task(
        id=str(uuid.uuid4()),
        title=body.title.strip(),
        completed=False,
        createdAt=datetime.now(timezone.utc),
    )
    return task_repo.create(task)


@router.patch("/{task_id}", status_code=200)
def update_task(task_id: str, body: UpdateTaskRequest):
    """Mark a task as complete/incomplete."""
    _validate_id(task_id)

    task = task_repo.update(task_id, completed=body.completed)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: str):
    """Delete a task by ID."""
    _validate_id(task_id)

    deleted = task_repo.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Task not found")
