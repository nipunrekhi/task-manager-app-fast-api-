from datetime import datetime
from typing import Sequence

from sqlalchemy import or_
from sqlmodel import Session, select
from models.task import Task
from schemas.task import UpdateTaskRequest

from core.logging import get_logger

logger = get_logger(__name__)


class TaskRepository:
    def __init__(self, session: Session):
        self.session = session

    def save(self, task: Task) -> Task:
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def get(self, task_id: int) -> Task | None:
        task = self.session.get(Task, task_id)
        return task

    def get_all(
        self, page: int, limit: int, completed: bool | None, search: str
    ) -> Sequence[Task]:
        statment = select(Task)

        if completed is not None:
            statment = statment.where(Task.completed == completed)

        if search is not None:
            statment = statment.where(
                or_(
                    Task.title.ilike(  # pyright: ignore[reportAttributeAccessIssue]
                        f"%{search}%"
                    ),  # pyright: ignore[reportAttributeAccessIssue]
                    Task.description.ilike(  # pyright: ignore[reportAttributeAccessIssue, reportOptionalMemberAccess]
                        f"%{search}%"
                    ),
                )
            )

        statment = statment.offset((page - 1) * limit).limit(limit)

        return self.session.exec(statment).all()

    def delete(self, task_id: int) -> None:
        task = self.get(task_id)
        self.session.delete(task)
        self.session.commit()

    def update(self, task_id: int, task: UpdateTaskRequest):
        existing_task = self.get(task_id)
        if existing_task is None:
            return None
        existing_task.title = task.title
        if task.description is not None:
            existing_task.description = task.description
        existing_task.completed = task.completed
        existing_task.updated_at = datetime.now()
        self.session.add(existing_task)
        self.session.commit()
        self.session.refresh(existing_task)
        return existing_task
