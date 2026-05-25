from typing import Dict, List, Optional
from app.models import Task


class TaskRepository:
    """In-memory task store. Swappable with any persistent backend."""

    def __init__(self):
        self._store: Dict[str, Task] = {}

    def create(self, task: Task) -> Task:
        self._store[task.id] = task
        return task

    def get_all(self) -> List[Task]:
        return list(self._store.values())

    def get_by_id(self, task_id: str) -> Optional[Task]:
        return self._store.get(task_id)

    def update(self, task_id: str, **fields) -> Optional[Task]:
        task = self._store.get(task_id)
        if task is None:
            return None
        updated = task.model_copy(update=fields)
        self._store[task_id] = updated
        return updated

    def delete(self, task_id: str) -> bool:
        if task_id not in self._store:
            return False
        del self._store[task_id]
        return True


# Module-level singleton – can be replaced in tests or DI
task_repo = TaskRepository()
