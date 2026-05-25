import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import repository as repo_module
from app.repository import TaskRepository


@pytest.fixture(autouse=True)
def fresh_store(monkeypatch):
    """Replace the repo singleton with a fresh in-memory store for each test."""
    fresh = TaskRepository()
    monkeypatch.setattr(repo_module, "task_repo", fresh)
    # Also patch the reference imported in the router
    import app.routers.tasks as tasks_router
    monkeypatch.setattr(tasks_router, "task_repo", fresh)
    return fresh


@pytest.fixture
def client():
    return TestClient(app)


# ── Health ─────────────────────────────────────────────────────────────────

def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


# ── GET /tasks ──────────────────────────────────────────────────────────────

def test_get_tasks_empty(client):
    r = client.get("/tasks")
    assert r.status_code == 200
    assert r.json() == []


def test_get_tasks_returns_created(client):
    client.post("/tasks", json={"title": "Buy milk"})
    r = client.get("/tasks")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 1
    assert data[0]["title"] == "Buy milk"


# ── POST /tasks ─────────────────────────────────────────────────────────────

def test_create_task(client):
    r = client.post("/tasks", json={"title": "Write tests"})
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == "Write tests"
    assert data["completed"] is False
    assert "id" in data
    assert "createdAt" in data


def test_create_task_missing_title(client):
    r = client.post("/tasks", json={})
    assert r.status_code == 422  # FastAPI validation


def test_create_task_empty_title(client):
    r = client.post("/tasks", json={"title": "   "})
    assert r.status_code == 400


# ── PATCH /tasks/:id ────────────────────────────────────────────────────────

def test_patch_task_complete(client):
    created = client.post("/tasks", json={"title": "Do laundry"}).json()
    task_id = created["id"]

    r = client.patch(f"/tasks/{task_id}", json={"completed": True})
    assert r.status_code == 200
    assert r.json()["completed"] is True


def test_patch_task_not_found(client):
    valid_uuid = "00000000-0000-0000-0000-000000000000"
    r = client.patch(f"/tasks/{valid_uuid}", json={"completed": True})
    assert r.status_code == 404


def test_patch_task_invalid_id(client):
    r = client.patch("/tasks/not-a-uuid", json={"completed": True})
    assert r.status_code == 400


# ── DELETE /tasks/:id ────────────────────────────────────────────────────────

def test_delete_task(client):
    created = client.post("/tasks", json={"title": "Take out trash"}).json()
    task_id = created["id"]

    r = client.delete(f"/tasks/{task_id}")
    assert r.status_code == 204

    tasks = client.get("/tasks").json()
    assert all(t["id"] != task_id for t in tasks)


def test_delete_task_not_found(client):
    valid_uuid = "00000000-0000-0000-0000-000000000000"
    r = client.delete(f"/tasks/{valid_uuid}")
    assert r.status_code == 404


def test_delete_task_invalid_id(client):
    r = client.delete("/tasks/bad-id")
    assert r.status_code == 400
