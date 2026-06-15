from fastapi import HTTPException, status
from models.user import User
from repositories.user_repository import UserRepository
from schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshTokenResponse,
    RegisterRequest,
)
from repositories.refresh_token_repository import RefreshTokenRepository
from models.refresh_token import RefreshToken
from utils.helpers import (
    as_utc,
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_token,
    utc_now,
    verify_password,
)
from core.logging import get_logger

logger = get_logger(__name__)


class AuthService:
    def __init__(
        self,
        repository: UserRepository,
        refresh_token_repository: RefreshTokenRepository,
    ):
        self.repository = repository
        self.refresh_token_repository = refresh_token_repository

    def login(self, auth: LoginRequest):
        user = self.repository.get_by_email(auth.email)
        logger.info(f"User: {user}")
        if not user or not verify_password(auth.password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials"
            )
        token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)

        hash_refresh_token = hash_token(refresh_token)

        self.refresh_token_repository.save(
            RefreshToken(
                token_hash=hash_refresh_token,
                user_id=user.id,
            )
        )

        return LoginResponse(
            access_token=token,
            refresh_token=refresh_token,
        )

    def register(self, auth: RegisterRequest):
        if self.repository.get_by_email(auth.email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
            )
        user = User(
            username=auth.username,
            email=auth.email,
            password=hash_password(auth.password),
        )
        return self.repository.save(user)

    def refresh_token(self, refresh_token: str):
        # Hash incoming token
        hashed_token = hash_token(refresh_token)
        logger.info("Refreshing access token")

        # Fetch token from database
        stored_refresh_token = self.refresh_token_repository.get_by_token_hash(
            hashed_token
        )

        # Validate token
        if stored_refresh_token is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        if stored_refresh_token.revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has been revoked",
            )

        if as_utc(stored_refresh_token.expires_at) < utc_now():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token has expired",
            )

        logger.info(f"Refresh token is valid", stored_refresh_token)

        # Revoke old refresh token
        stored_refresh_token.revoked = True
        self.refresh_token_repository.save(stored_refresh_token)

        # Generate new refresh token
        new_refresh_token = create_refresh_token(stored_refresh_token.user_id)

        new_refresh_token_record = RefreshToken(
            user_id=stored_refresh_token.user_id,
            token_hash=hash_token(new_refresh_token),
        )

        self.refresh_token_repository.save(new_refresh_token_record)

        # Generate new access token
        access_token = create_access_token(stored_refresh_token.user_id)

        return RefreshTokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
        )

    def logout(self, refresh_token: str):
        hashed_token = hash_token(refresh_token)
        stored_refresh_token = self.refresh_token_repository.get_by_token_hash(
            hashed_token
        )
        if not stored_refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token not found",
            )
        stored_refresh_token.revoked = True
        self.refresh_token_repository.save(stored_refresh_token)

        return True
