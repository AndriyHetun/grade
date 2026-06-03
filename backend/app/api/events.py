from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.personnel import Personnel
from app.models.personnel_event import PersonnelEvent
from app.models.user import User
from app.schemas.event import EventCreate, EventOut

router = APIRouter(prefix="/api/personnel", tags=["Events"])


def _to_out(e: PersonnelEvent) -> EventOut:
    return EventOut(
        id=e.id,
        personnel_id=e.personnel_id,
        event_type=e.event_type,
        description=e.description,
        old_value=e.old_value,
        new_value=e.new_value,
        order_number=e.order_number,
        event_date=e.event_date,
        created_by_name=e.created_by.full_name if e.created_by else None,
        created_at=e.created_at,
    )


@router.get("/{personnel_id}/events", response_model=list[EventOut])
async def list_events(
    personnel_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[EventOut]:
    res = await db.execute(
        select(PersonnelEvent)
        .where(PersonnelEvent.personnel_id == personnel_id)
        .order_by(PersonnelEvent.event_date.desc(), PersonnelEvent.created_at.desc())
    )
    return [_to_out(e) for e in res.scalars().all()]


@router.post("/{personnel_id}/events", response_model=EventOut, status_code=201)
async def create_event(
    personnel_id: int,
    payload: EventCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> EventOut:
    person = await db.get(Personnel, personnel_id)
    if not person:
        raise HTTPException(404, "Особу не знайдено")
    ev = PersonnelEvent(
        personnel_id=personnel_id,
        event_type=payload.event_type,
        description=payload.description,
        old_value=payload.old_value,
        new_value=payload.new_value,
        order_number=payload.order_number,
        event_date=payload.event_date,
        created_by_id=user.id,
    )
    db.add(ev)
    await db.commit()
    await db.refresh(ev)
    return _to_out(ev)
