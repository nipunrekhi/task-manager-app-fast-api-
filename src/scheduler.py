from apscheduler.schedulers.background import BackgroundScheduler

from core.logging import get_logger
from services.cleanup_service import cleanup_expired_refresh_tokens

scheduler = BackgroundScheduler()


def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(
            cleanup_expired_refresh_tokens,
            trigger="interval",
            minutes=1,
            id="cleanup_expired_refresh_tokens",
            replace_existing=True,
        )
        scheduler.start()
        logger = get_logger(__name__)
        logger.info("Background scheduler started")


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
