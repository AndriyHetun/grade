from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.position import Position
from app.models.user import User
from app.schemas.position import PositionCreate, PositionOut, PositionUpdate

router = APIRouter(prefix="/api/positions", tags=["Positions"])


@router.get("", response_model=list[PositionOut])
async def list_positions(
    unit_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[PositionOut]:
    stmt = select(Position).order_by(Position.title)
    if unit_id is not None:
        stmt = stmt.where(Position.unit_id == unit_id)
    res = await db.execute(stmt)
    return [PositionOut.model_validate(p) for p in res.scalars().all()]


@router.post("", response_model=PositionOut, status_code=201)
async def create_position(
    payload: PositionCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> PositionOut:
    pos = Position(**payload.model_dump())
    db.add(pos)
    await db.commit()
    await db.refresh(pos)
    return PositionOut.model_validate(pos)


@router.put("/{position_id}", response_model=PositionOut)
async def update_position(
    position_id: int,
    payload: PositionUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> PositionOut:
    pos = await db.get(Position, position_id)
    if not pos:
        raise HTTPException(404, "Посаду не знайдено")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(pos, k, v)
    await db.commit()
    await db.refresh(pos)
    return PositionOut.model_validate(pos)


@router.delete("/{position_id}", status_code=204)
async def delete_position(
    position_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> None:
    pos = await db.get(Position, position_id)
    if not pos:
        raise HTTPException(404, "Посаду не знайдено")
    await db.delete(pos)
    await db.commit()
