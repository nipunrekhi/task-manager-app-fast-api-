from datetime import datetime

from sqlmodel import Field, SQLModel


class Task(SQLModel, table=True):
    title: str = Field(min_length=1, max_length=100, nullable=False)
    description: str | None = Field(default=None, max_length=255, nullable=True)
    id: int = Field(default=None, primary_key=True)
    completed: bool = Field(default=False, nullable=False)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
