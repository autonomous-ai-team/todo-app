# Todo App API

A lightweight REST API for managing tasks, built with **FastAPI**.

## Requirements

- Python 3.9+

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

## Endpoints

| Method | Path            | Description              |
|--------|-----------------|--------------------------|
| GET    | /health         | Health check             |
| GET    | /tasks          | List all tasks           |
| POST   | /tasks          | Create a task            |
| PATCH  | /tasks/:id      | Update a task            |
| DELETE | /tasks/:id      | Delete a task            |

## Test

```bash
pytest
```
