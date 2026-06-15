from fastapi import Depends

from dependencies.db import SessionDep
from repositories.refresh_token_repository import RefreshTokenRepository
from repositories.task_repository import TaskRepository
from repositories.user_repository import UserRepository
from services.auth_service import AuthService
from services.task_service import TaskService


def get_user_repository(session: SessionDep) -> UserRepository:
    return UserRepository(session)


def get_refresh_token_repository(session: SessionDep) -> RefreshTokenRepository:
    return RefreshTokenRepository(session)


def get_auth_service(
    repository: UserRepository = Depends(get_user_repository),
    refresh_token_repository: RefreshTokenRepository = Depends(
        get_refresh_token_repository
    ),
) -> AuthService:
    return AuthService(repository, refresh_token_repository)


def get_task_repository(session: SessionDep) -> TaskRepository:
    return TaskRepository(session)


def get_task_service(
    repository: TaskRepository = Depends(get_task_repository),
) -> TaskService:
    return TaskService(repository)
