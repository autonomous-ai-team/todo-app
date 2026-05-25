from pydantic import BaseModel
from datetime import datetime


class Task(BaseModel):
    id: str
    title: str
    completed: bool
    createdAt: datetime
