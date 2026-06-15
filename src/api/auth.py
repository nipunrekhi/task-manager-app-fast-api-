from fastapi import APIRouter, Depends, status

from dependencies.services import get_auth_service
from models.user import User
from schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshTokenResponse,
    RegisterRequest,
)
from schemas.response import ApiResponse
from services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Auth API"])


@router.post(
    "/login", status_code=status.HTTP_200_OK, response_model=ApiResponse[LoginResponse]
)
def login(auth: LoginRequest, service: AuthService = Depends(get_auth_service)):
    logged_in_user = service.login(auth)
    return ApiResponse(message="Login successful", data=logged_in_user)


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=ApiResponse[User],
)
def register(auth: RegisterRequest, service: AuthService = Depends(get_auth_service)):
    created_user = service.register(auth)
    return ApiResponse(message="Register successful", data=created_user)


@router.post(
    "/refresh",
    status_code=status.HTTP_200_OK,
    response_model=ApiResponse[RefreshTokenResponse],
)
def refresh_token(refresh_token: str, service: AuthService = Depends(get_auth_service)):
    token_response = service.refresh_token(refresh_token)
    return ApiResponse(message="Refresh token successful", data=token_response)


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    response_model=ApiResponse[None],
)
def logout(refresh_token: str, service: AuthService = Depends(get_auth_service)):
    service.logout(refresh_token)
    return ApiResponse(message="Logout successful")
