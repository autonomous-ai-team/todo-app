from fastapi import FastAPI
from app.routers import tasks

app = FastAPI(title="Todo App API")

app.include_router(tasks.router)


@app.get("/health", status_code=200)
def health_check():
    return {"status": "ok"}
