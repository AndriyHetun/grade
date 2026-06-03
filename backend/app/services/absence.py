from datetime import date

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import ABSENCE_TYPE_TO_STATUS, AbsenceType, EventType, PersonnelStatus
from app.models.absence import Absence
from app.models.personnel import Personnel
from app.services.personnel import add_event


async def has_overlap(
    db: AsyncSession,
    personnel_id: int,
    start: date,
    end: date,
    exclude_id: int | None = None,
) -> bool:
    stmt = select(Absence).where(
        and_(
            Absence.personnel_id == personnel_id,
            Absence.start_date <= end,
            Absence.end_date >= start,
        )
    )
    if exclude_id is not None:
        stmt = stmt.where(Absence.id != exclude_id)
    res = await db.execute(stmt)
    return res.scalar_one_or_none() is not None


async def apply_status_for_current_absence(
    db: AsyncSession, person: Personnel, user_id: int | None = None
) -> None:
    today = date.today()
    res = await db.execute(
        select(Absence)
        .where(
            Absence.personnel_id == person.id,
            Absence.start_date <= today,
            Absence.end_date >= today,
        )
        .order_by(Absence.start_date.desc())
    )
    current = res.scalars().first()

    if person.dismiss_date is not None:
        return

    if current is not None:
        new_status = ABSENCE_TYPE_TO_STATUS.get(current.type, PersonnelStatus.ACTIVE)
    else:
        new_status = PersonnelStatus.ACTIVE

    if person.status != new_status:
        old = person.status.value
        person.status = new_status
        await add_event(
            db,
            person.id,
            EventType.ABSENCE,
            f"Автоматична зміна статусу за відсутністю: {old} → {new_status.value}",
            old_value={"status": old},
            new_value={"status": new_status.value},
            created_by_id=user_id,
        )


async def create_absence(
    db: AsyncSession,
    person: Personnel,
    abs_type: AbsenceType,
    start: date,
    end: date,
    reason: str | None,
    order_number: str | None,
    approved_by: str | None,
    user_id: int | None,
) -> Absence:
    absence = Absence(
        personnel_id=person.id,
        type=abs_type,
        start_date=start,
        end_date=end,
        reason=reason,
        order_number=order_number,
        approved_by=approved_by,
        created_by_id=user_id,
    )
    db.add(absence)
    await db.flush()

    await add_event(
        db,
        person.id,
        EventType.ABSENCE,
        f"Створено відсутність ({abs_type.value}) з {start} до {end}",
        new_value={
            "type": abs_type.value,
            "start": str(start),
            "end": str(end),
            "reason": reason,
        },
        order_number=order_number,
        created_by_id=user_id,
    )
    await apply_status_for_current_absence(db, person, user_id)
    return absence
