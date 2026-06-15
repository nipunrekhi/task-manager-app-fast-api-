from fastapi import APIRouter, Depends, status

from dependencies.services import get_task_service
from models.task import Task
from schemas.response import ApiResponse
from schemas.task import CreateTaskRequest, UpdateTaskRequest
from services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["Tasks API"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ApiResponse[Task])
def create_task(
    task: CreateTaskRequest, service: TaskService = Depends(get_task_service)
):
    created = service.create_task(task)
    return ApiResponse(message="Task created successfully", data=created)


@router.get(
    "/{task_id}", status_code=status.HTTP_200_OK, response_model=ApiResponse[Task]
)
def get_task_by_id(task_id: int, service: TaskService = Depends(get_task_service)):
    task = service.get_task(task_id)
    return ApiResponse(message="Task fetched successfully", data=task)


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=ApiResponse[list[Task]],
)
def get_tasks(
    page: int = 1,
    limit: int = 10,
    completed: bool | None = None,
    search: str = "",
    service: TaskService = Depends(get_task_service),
):
    tasks = service.get_tasks(page, limit, completed, search)
    return ApiResponse(message="Tasks fetched successfully", data=tasks)


@router.patch(
    "/{task_id}", status_code=status.HTTP_201_CREATED, response_model=ApiResponse[Task]
)
def update_task(
    task_id: int,
    task: UpdateTaskRequest,
    service: TaskService = Depends(get_task_service),
):
    updated = service.update_task(task_id, task)
    return ApiResponse(message="Task updated successfully", data=updated)


@router.delete(
    "/{task_id}", status_code=status.HTTP_200_OK, response_model=ApiResponse[None]
)
def delete_task(task_id: int, service: TaskService = Depends(get_task_service)):
    service.delete_task(task_id)
    return ApiResponse(message="Task deleted successfully")
