from http import HTTPStatus

from fastapi import HTTPException
from core.decorators import cacheable, invalidate
from models.task import Task

from schemas.task import CreateTaskRequest, UpdateTaskRequest
from core.logging import get_logger
from repositories.task_repository import TaskRepository

logger = get_logger(__name__)


class TaskService:
    def __init__(self, repository: TaskRepository):
        self.repository = repository

    @invalidate("tasks")
    def create_task(self, task_data: CreateTaskRequest) -> Task:
        new_task = Task(title=task_data.title)
        if task_data.description is not None:
            new_task.description = task_data.description
        return self.repository.save(new_task)

    @cacheable("tasks")
    def get_tasks(
        self, page: int, limit: int, completed: bool | None, search: str
    ) -> list[Task]:
        search = (search or "").strip().lower()
        return list(self.repository.get_all(page, limit, completed, search))

    @cacheable("task")
    def get_task(self, task_id: int) -> Task | None:
        if not self.repository.get(task_id):
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND, detail="Task not found"
            )
        return self.repository.get(task_id)

    @invalidate("tasks")
    def delete_task(self, task_id: int) -> None:
        if not self.repository.get(task_id):
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND, detail="Task not found"
            )
        return self.repository.delete(task_id)

    @invalidate("tasks")
    def update_task(self, task_id: int, task: UpdateTaskRequest) -> Task | None:
        if not self.repository.get(task_id):
            raise HTTPException(
                status_code=HTTPStatus.NOT_FOUND, detail="Task not found"
            )
        return self.repository.update(task_id, task)
