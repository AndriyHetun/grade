from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.personnel import Personnel
from app.models.position import Position


async def refresh_position_occupied(db: AsyncSession, position_id: int) -> None:
    pos = await db.get(Position, position_id)
    if not pos:
        return
    res = await db.execute(
        select(Personnel.id).where(Personnel.position_id == position_id).limit(1)
    )
    pos.is_occupied = res.scalar_one_or_none() is not None
