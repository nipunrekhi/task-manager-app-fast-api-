from sqlmodel import Field, SQLModel
from uuid import UUID, uuid4
from datetime import datetime, timedelta, timezone

from core.config import settings


class RefreshToken(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)

    user_id: int = Field(foreign_key="user.id")

    token_hash: str

    expires_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
        + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )

    revoked: bool = False

    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
