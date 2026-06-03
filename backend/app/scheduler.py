import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.services.notification import (
    check_expiring_clearances,
    check_expiring_contracts,
)


logger = logging.getLogger("kadry.scheduler")
scheduler: AsyncIOScheduler | None = None


def start_scheduler() -> None:
    global scheduler
    if scheduler is not None:
        return
    scheduler = AsyncIOScheduler()
    scheduler.add_job(check_expiring_contracts, CronTrigger(hour=8, minute=0), id="contracts")
    scheduler.add_job(check_expiring_clearances, CronTrigger(hour=8, minute=5), id="clearances")
    scheduler.start()
    logger.info("KADRY scheduler started")


def stop_scheduler() -> None:
    global scheduler
    if scheduler is not None:
        scheduler.shutdown(wait=False)
        scheduler = None
