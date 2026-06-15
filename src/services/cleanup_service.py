from sqlmodel import Session, delete, or_

from core.logging import get_logger
from db.session import engine
from models.refresh_token import RefreshToken
from utils.helpers import utc_now

logger = get_logger(__name__)


def cleanup_expired_refresh_tokens():
    now = utc_now().replace(tzinfo=None)
    with Session(engine) as session:
        statement = delete(RefreshToken).where(
            or_(RefreshToken.revoked == True, RefreshToken.expires_at < now)
        )
        result = session.exec(statement)
        session.commit()
        logger.info("Deleted %s expired refresh tokens", result.rowcount)
