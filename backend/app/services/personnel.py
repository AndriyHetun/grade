import json
from datetime import date
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import EventType, PersonnelStatus
from app.models.personnel import Personnel
from app.models.personnel_event import PersonnelEvent


async def add_event(
    db: AsyncSession,
    personnel_id: int,
    event_type: EventType,
    description: str,
    *,
    old_value: Any = None,
    new_value: Any = None,
    order_number: str | None = None,
    event_date: date | None = None,
    created_by_id: int | None = None,
) -> PersonnelEvent:
    ev = PersonnelEvent(
        personnel_id=personnel_id,
        event_type=event_type,
        description=description,
        old_value=json.dumps(old_value, default=str, ensure_ascii=False) if old_value is not None else None,
        new_value=json.dumps(new_value, default=str, ensure_ascii=False) if new_value is not None else None,
        order_number=order_number,
        event_date=event_date or date.today(),
        created_by_id=created_by_id,
    )
    db.add(ev)
    await db.flush()
    return ev


async def handle_status_change(
    db: AsyncSession,
    person: Personnel,
    new_status: PersonnelStatus,
    user_id: int | None = None,
) -> None:
    if person.status == new_status:
        return
    old = person.status.value
    person.status = new_status
    await add_event(
        db,
        person.id,
        EventType.NOTE,
        f"Зміна статусу: {old} → {new_status.value}",
        old_value={"status": old},
        new_value={"status": new_status.value},
        created_by_id=user_id,
    )


async def dismiss_person(
    db: AsyncSession,
    person: Personnel,
    user_id: int | None = None,
) -> None:
    """Звільнення — окрема операція (не статус). Фіксує dismiss_date
    і знімає з посади. Запис залишається в архіві."""
    if person.dismiss_date is not None:
        return
    person.dismiss_date = date.today()
    person.position_id = None
    await add_event(
        db,
        person.id,
        EventType.DISMISSED,
        "Звільнення з військової служби",
        new_value={"dismiss_date": str(person.dismiss_date)},
        created_by_id=user_id,
    )
