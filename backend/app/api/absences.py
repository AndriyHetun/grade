from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import AbsenceType, UserRole
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.absence import Absence
from app.models.personnel import Personnel
from app.models.user import User
from app.schemas.absence import (
    AbsenceCreate,
    AbsenceOut,
    AbsenceUpdate,
    CalendarEvent,
)
from app.services.absence import (
    apply_status_for_current_absence,
    create_absence,
    has_overlap,
)
from app.services.unit import get_descendant_unit_ids

router = APIRouter(prefix="/api", tags=["Absences"])


def _to_out(a: Absence) -> AbsenceOut:
    p = a.personnel
    return AbsenceOut(
        id=a.id,
        personnel_id=a.personnel_id,
        type=a.type,
        start_date=a.start_date,
        end_date=a.end_date,
        reason=a.reason,
        order_number=a.order_number,
        approved_by=a.approved_by,
        personnel_name=f"{p.rank.value} {p.last_name} {p.first_name}" if p else None,
        unit_id=p.unit_id if p else None,
        unit_name=(p.unit.name if p and p.unit else None),
    )


@router.get("/absences", response_model=list[AbsenceOut])
async def list_absences(
    unit_id: int | None = Query(None),
    type: AbsenceType | None = Query(None),
    start_date: date | None = Query(None),
    end_date: date | None = Query(None),
    personnel_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[AbsenceOut]:
    stmt = select(Absence).join(Personnel, Personnel.id == Absence.personnel_id)

    if user.role == UserRole.COMMANDER and user.unit_id is not None:
        scope = await get_descendant_unit_ids(db, user.unit_id)
        stmt = stmt.where(Personnel.unit_id.in_(scope))

    if unit_id is not None:
        scope = await get_descendant_unit_ids(db, unit_id)
        stmt = stmt.where(Personnel.unit_id.in_(scope))
    if type is not None:
        stmt = stmt.where(Absence.type == type)
    if personnel_id is not None:
        stmt = stmt.where(Absence.personnel_id == personnel_id)
    if start_date is not None:
        stmt = stmt.where(Absence.end_date >= start_date)
    if end_date is not None:
        stmt = stmt.where(Absence.start_date <= end_date)

    stmt = stmt.order_by(Absence.start_date.desc())
    res = await db.execute(stmt)
    return [_to_out(a) for a in res.scalars().all()]


@router.get("/absences/calendar", response_model=list[CalendarEvent])
async def calendar(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[CalendarEvent]:
    from calendar import monthrange
    last = monthrange(year, month)[1]
    period_start = date(year, month, 1)
    period_end = date(year, month, last)

    stmt = (
        select(Absence)
        .join(Personnel, Personnel.id == Absence.personnel_id)
        .where(and_(Absence.start_date <= period_end, Absence.end_date >= period_start))
    )
    if user.role == UserRole.COMMANDER and user.unit_id is not None:
        scope = await get_descendant_unit_ids(db, user.unit_id)
        stmt = stmt.where(Personnel.unit_id.in_(scope))

    res = await db.execute(stmt)
    out: list[CalendarEvent] = []
    for a in res.scalars().all():
        p = a.personnel
        title = (
            f"{p.rank.value} {p.last_name} {p.first_name[:1]}. — {a.type.value}"
            if p else a.type.value
        )
        out.append(
            CalendarEvent(
                id=a.id,
                title=title,
                start=a.start_date,
                end=a.end_date,
                type=a.type,
                personnel_id=a.personnel_id,
            )
        )
    return out


@router.get("/personnel/{personnel_id}/absences", response_model=list[AbsenceOut])
async def list_for_person(
    personnel_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[AbsenceOut]:
    res = await db.execute(
        select(Absence)
        .where(Absence.personnel_id == personnel_id)
        .order_by(Absence.start_date.desc())
    )
    return [_to_out(a) for a in res.scalars().all()]


@router.post("/personnel/{personnel_id}/absences", response_model=AbsenceOut, status_code=201)
async def add_for_person(
    personnel_id: int,
    payload: AbsenceCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> AbsenceOut:
    person = await db.get(Personnel, personnel_id)
    if not person:
        raise HTTPException(404, "Особу не знайдено")
    if payload.end_date < payload.start_date:
        raise HTTPException(400, "Дата кінця раніше дати початку")
    if await has_overlap(db, personnel_id, payload.start_date, payload.end_date):
        raise HTTPException(409, "Період перетинається з існуючою відсутністю")

    absence = await create_absence(
        db, person,
        payload.type, payload.start_date, payload.end_date,
        payload.reason, payload.order_number, payload.approved_by,
        user.id,
    )
    await db.commit()
    await db.refresh(absence)
    return _to_out(absence)


@router.put("/personnel/{personnel_id}/absences/{aid}", response_model=AbsenceOut)
async def update_absence(
    personnel_id: int,
    aid: int,
    payload: AbsenceUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> AbsenceOut:
    a = await db.get(Absence, aid)
    if not a or a.personnel_id != personnel_id:
        raise HTTPException(404, "Відсутність не знайдено")

    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(a, k, v)
    if a.end_date < a.start_date:
        raise HTTPException(400, "Дата кінця раніше дати початку")
    if await has_overlap(db, personnel_id, a.start_date, a.end_date, exclude_id=a.id):
        raise HTTPException(409, "Період перетинається з існуючою відсутністю")

    person = await db.get(Personnel, personnel_id)
    await apply_status_for_current_absence(db, person, user.id)
    await db.commit()
    await db.refresh(a)
    return _to_out(a)


@router.delete("/personnel/{personnel_id}/absences/{aid}", status_code=204)
async def delete_absence(
    personnel_id: int,
    aid: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> None:
    a = await db.get(Absence, aid)
    if not a or a.personnel_id != personnel_id:
        raise HTTPException(404, "Відсутність не знайдено")
    person = await db.get(Personnel, personnel_id)
    await db.delete(a)
    await db.flush()
    await apply_status_for_current_absence(db, person, user.id)
    await db.commit()
