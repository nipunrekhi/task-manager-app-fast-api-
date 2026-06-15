from pydantic import BaseModel, Field


class TaskBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
    )


class CreateTaskRequest(TaskBase):
    pass


class UpdateTaskRequest(TaskBase):
    completed: bool = False
