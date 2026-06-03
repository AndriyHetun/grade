import logging
from datetime import date, timedelta

from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models.personnel import Personnel


logger = logging.getLogger("kadry.notifications")


async def check_expiring_contracts() -> None:
    today = date.today()
    horizon = today + timedelta(days=30)
    async with AsyncSessionLocal() as db:
        res = await db.execute(
            select(Personnel).where(
                Personnel.dismiss_date.is_(None),
                Personnel.contract_end.is_not(None),
                Personnel.contract_end >= today,
                Personnel.contract_end <= horizon,
            )
        )
        rows = list(res.scalars().all())
    if rows:
        logger.warning(
            "[KADRY] Контракти що закінчуються найближчі 30 днів: %d осіб", len(rows)
        )
        for p in rows:
            days_left = (p.contract_end - today).days
            logger.warning(
                "  - %s %s %s, контракт до %s (%d днів)",
                p.rank.value, p.last_name, p.first_name,
                p.contract_end.strftime("%d.%m.%Y"), days_left,
            )


async def check_expiring_clearances() -> None:
    today = date.today()
    horizon = today + timedelta(days=30)
    async with AsyncSessionLocal() as db:
        res = await db.execute(
            select(Personnel).where(
                Personnel.dismiss_date.is_(None),
                Personnel.clearance_expires.is_not(None),
                Personnel.clearance_expires >= today,
                Personnel.clearance_expires <= horizon,
            )
        )
        rows = list(res.scalars().all())
    if rows:
        logger.warning(
            "[KADRY] Допуски що закінчуються найближчі 30 днів: %d осіб", len(rows)
        )
        for p in rows:
            days_left = (p.clearance_expires - today).days
            logger.warning(
                "  - %s %s %s, допуск до %s (%d днів)",
                p.rank.value, p.last_name, p.first_name,
                p.clearance_expires.strftime("%d.%m.%Y"), days_left,
            )
