from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import AbsenceType, PersonnelCategory, PersonnelStatus, UserRole
from app.database import get_db
from app.dependencies import get_current_user
from app.models.absence import Absence
from app.models.personnel import Personnel
from app.models.position import Position
from app.models.unit import Unit
from app.models.user import User
from app.services import report_excel, report_pdf
from app.services.unit import get_descendant_unit_ids

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def _resp(content: bytes, mime: str, filename: str) -> Response:
    return Response(
        content=content,
        media_type=mime,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _format_mime(fmt: str) -> tuple[str, str]:
    if fmt == "excel":
        return (
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "xlsx",
        )
    if fmt == "pdf":
        return "application/pdf", "pdf"
    raise HTTPException(400, "Невідомий формат: pdf або excel")


async def _scope_for(db: AsyncSession, user: User, unit_id: int | None) -> list[int] | None:
    """Resolve hierarchical scope honouring the user's role and an optional unit filter.

    Returns the list of allowed unit ids, or None when no restriction is needed.
    """
    base: list[int] | None = None
    if user.role == UserRole.COMMANDER and user.unit_id is not None:
        base = await get_descendant_unit_ids(db, user.unit_id)
    if unit_id is not None:
        narrowed = await get_descendant_unit_ids(db, unit_id)
        if base is None:
            base = narrowed
        else:
            if unit_id not in base:
                raise HTTPException(403, "Підрозділ поза вашим доступом")
            base = [u for u in narrowed if u in set(base)]
    return base


async def _assert_unit_in_user_scope(
    db: AsyncSession,
    user: User,
    unit_id: int | None,
) -> None:
    if unit_id is None or user.role != UserRole.COMMANDER or user.unit_id is None:
        return
    scope = await get_descendant_unit_ids(db, user.unit_id)
    if unit_id not in scope:
        raise HTTPException(403, "Підрозділ поза вашим доступом")


@router.get("/personnel-list")
async def personnel_list_report(
    unit_id: int | None = Query(None),
    status: PersonnelStatus | None = Query(None),
    category: PersonnelCategory | None = Query(None),
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    mime, ext = _format_mime(format)
    stmt = select(Personnel).where(Personnel.dismiss_date.is_(None))

    scope = await _scope_for(db, user, unit_id)
    unit_name: str | None = None
    if unit_id is not None:
        u = await db.get(Unit, unit_id)
        unit_name = u.name if u else None
    if scope is not None:
        stmt = stmt.where(Personnel.unit_id.in_(scope))
    if status is not None:
        stmt = stmt.where(Personnel.status == status)
    if category is not None:
        stmt = stmt.where(Personnel.category == category)

    stmt = stmt.order_by(Personnel.last_name, Personnel.first_name)
    res = await db.execute(stmt)
    rows = list(res.scalars().all())

    if format == "pdf":
        data = report_pdf.personnel_list_pdf(rows, unit_name=unit_name)
    else:
        data = report_excel.personnel_list_xlsx(rows, unit_name=unit_name)
    return _resp(data, mime, f"personnel_list.{ext}")


@router.get("/staffing")
async def staffing_report(
    unit_id: int | None = Query(None),
    category: PersonnelCategory | None = Query(None),
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    mime, ext = _format_mime(format)
    scope = await _scope_for(db, user, unit_id)
    units_stmt = select(Unit).order_by(Unit.name)
    if scope is not None:
        units_stmt = units_stmt.where(Unit.id.in_(scope))
    units_res = await db.execute(units_stmt)
    units = list(units_res.scalars().all())

    rows = []
    for u in units:
        descendant_ids = await get_descendant_unit_ids(db, u.id)
        actual_filters = [
            Personnel.unit_id.in_(descendant_ids),
            Personnel.dismiss_date.is_(None),
        ]
        if category is not None:
            actual_filters.append(Personnel.category == category)
        actual_q = await db.execute(
            select(func.count(Personnel.id)).where(*actual_filters)
        )
        actual = actual_q.scalar_one() or 0
        staff_q = await db.execute(
            select(func.coalesce(func.sum(Unit.staff_count), 0)).where(
                Unit.id.in_(descendant_ids)
            )
        )
        staff = staff_q.scalar_one() or 0
        pct = (actual / staff * 100.0) if staff else 0.0
        rows.append(
            {
                "unit_name": u.name,
                "staff_count": staff,
                "actual_count": actual,
                "percent": round(pct, 1),
            }
        )

    if format == "pdf":
        data = report_pdf.staffing_pdf(rows)
    else:
        data = report_excel.staffing_xlsx(rows)
    return _resp(data, mime, f"staffing.{ext}")


@router.get("/stroyova-zapyska")
async def stroyova_zapyska(
    unit_id: int | None = Query(None),
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    """Стройова записка з деталізацією за статусами."""
    mime, ext = _format_mime(format)
    await _assert_unit_in_user_scope(db, user, unit_id)

    # Decide which units to list as rows.
    if unit_id is not None:
        # Direct children of selected unit + the unit itself.
        u = await db.get(Unit, unit_id)
        if not u:
            raise HTTPException(404, "Підрозділ не знайдено")
        children_q = await db.execute(
            select(Unit).where(Unit.parent_id == unit_id).order_by(Unit.name)
        )
        units = list(children_q.scalars().all()) or [u]
    elif user.role == UserRole.COMMANDER and user.unit_id is not None:
        children_q = await db.execute(
            select(Unit).where(Unit.parent_id == user.unit_id).order_by(Unit.name)
        )
        units = list(children_q.scalars().all())
        if not units:
            root = await db.get(Unit, user.unit_id)
            units = [root] if root else []
    else:
        # Show top-level units (children of root).
        roots_q = await db.execute(
            select(Unit).where(Unit.parent_id.is_(None)).order_by(Unit.name)
        )
        roots = list(roots_q.scalars().all())
        if len(roots) == 1:
            children_q = await db.execute(
                select(Unit).where(Unit.parent_id == roots[0].id).order_by(Unit.name)
            )
            units = list(children_q.scalars().all())
        else:
            units = roots

    rows = []
    for u in units:
        descendant_ids = await get_descendant_unit_ids(db, u.id)

        by_status_q = await db.execute(
            select(Personnel.status, func.count(Personnel.id))
            .where(Personnel.unit_id.in_(descendant_ids))
            .group_by(Personnel.status)
        )
        by_status = {s: c for s, c in by_status_q.all()}

        actual = sum(by_status.values())

        staff_q = await db.execute(
            select(func.coalesce(func.sum(Unit.staff_count), 0)).where(Unit.id.in_(descendant_ids))
        )
        staff = staff_q.scalar_one() or 0

        # Vacant = sum(position.count where not occupied) over descendant units.
        vac_q = await db.execute(
            select(func.coalesce(func.sum(Position.count), 0)).where(
                Position.unit_id.in_(descendant_ids),
                Position.is_occupied.is_(False),
            )
        )
        vacant = vac_q.scalar_one() or 0

        rows.append({
            "unit_name": u.name,
            "staff": staff,
            "actual": actual,
            "active":   by_status.get(PersonnelStatus.ACTIVE, 0),
            "on_leave": by_status.get(PersonnelStatus.ON_LEAVE, 0),
            "detached": by_status.get(PersonnelStatus.DETACHED, 0),
            "sick":     by_status.get(PersonnelStatus.SICK, 0),
            "vacant":   vacant,
        })

    if format == "pdf":
        data = report_pdf.stroyova_zapyska_pdf(rows)
    else:
        data = report_excel.stroyova_zapyska_xlsx(rows)
    return _resp(data, mime, f"stroyova_zapyska.{ext}")


@router.get("/leave-schedule")
async def leave_schedule(
    year: int = Query(...),
    unit_id: int | None = Query(None),
    category: PersonnelCategory | None = Query(None),
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    """Зведений графік відпусток за рік."""
    mime, ext = _format_mime(format)
    period_start = date(year, 1, 1)
    period_end = date(year, 12, 31)

    stmt = (
        select(Absence)
        .join(Personnel, Personnel.id == Absence.personnel_id)
        .where(
            Absence.type == AbsenceType.LEAVE,
            Absence.start_date <= period_end,
            Absence.end_date >= period_start,
        )
    )
    scope = await _scope_for(db, user, unit_id)
    if scope is not None:
        stmt = stmt.where(Personnel.unit_id.in_(scope))
    if category is not None:
        stmt = stmt.where(Personnel.category == category)

    stmt = stmt.order_by(Personnel.unit_id, Absence.start_date)
    res = await db.execute(stmt)
    absences = list(res.scalars().all())

    rows = []
    for a in absences:
        p = a.personnel
        rows.append({
            "unit_name": p.unit.name if p and p.unit else "—",
            "rank": p.rank.value if p else "—",
            "personnel_name": f"{p.last_name} {p.first_name} {p.middle_name or ''}".strip() if p else "—",
            "position": p.position.title if p and p.position else None,
            "type": a.type.value,
            "start_date": a.start_date,
            "end_date": a.end_date,
            "days": (a.end_date - a.start_date).days + 1,
        })

    if format == "pdf":
        data = report_pdf.leave_schedule_pdf(rows, year)
    else:
        data = report_excel.leave_schedule_xlsx(rows, year)
    return _resp(data, mime, f"leave_schedule_{year}.{ext}")


@router.get("/vacancies")
async def vacancies_report(
    unit_id: int | None = Query(None),
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    """Журнал вакантних посад."""
    mime, ext = _format_mime(format)

    scope = await _scope_for(db, user, unit_id)

    stmt = (
        select(Position, Unit)
        .join(Unit, Unit.id == Position.unit_id)
        .where(Position.is_occupied.is_(False))
        .order_by(Unit.name, Position.title)
    )
    if scope is not None:
        stmt = stmt.where(Position.unit_id.in_(scope))

    res = await db.execute(stmt)
    rows = []
    for pos, u in res.all():
        # `count` is total slots; occupied count is the personnel currently in this position.
        cnt_q = await db.execute(
            select(func.count(Personnel.id)).where(Personnel.position_id == pos.id)
        )
        occupied = cnt_q.scalar_one() or 0
        vacant = max(0, pos.count - occupied)
        if vacant == 0:
            continue
        rows.append({
            "unit_name": u.name,
            "title": pos.title,
            "rank_min": pos.rank_min.value,
            "rank_max": pos.rank_max.value,
            "total_count": pos.count,
            "vacant_count": vacant,
        })

    if format == "pdf":
        data = report_pdf.vacancies_pdf(rows)
    else:
        data = report_excel.vacancies_xlsx(rows)
    return _resp(data, mime, f"vacancies.{ext}")


@router.get("/absences")
async def absences_report(
    start_date: date = Query(...),
    end_date: date = Query(...),
    unit_id: int | None = Query(None),
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    mime, ext = _format_mime(format)
    stmt = (
        select(Absence)
        .join(Personnel, Personnel.id == Absence.personnel_id)
        .where(Absence.start_date <= end_date, Absence.end_date >= start_date)
    )

    scope = await _scope_for(db, user, unit_id)
    if scope is not None:
        stmt = stmt.where(Personnel.unit_id.in_(scope))

    stmt = stmt.order_by(Absence.start_date)
    res = await db.execute(stmt)
    rows = list(res.scalars().all())

    if format == "pdf":
        data = report_pdf.absences_pdf(rows, start_date, end_date)
    else:
        data = report_excel.absences_xlsx(rows, start_date, end_date)
    return _resp(data, mime, f"absences.{ext}")


@router.get("/contracts-expiring")
async def contracts_expiring_report(
    days: int = Query(30, ge=1, le=365),
    unit_id: int | None = Query(None),
    format: str = Query("pdf"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Response:
    mime, ext = _format_mime(format)
    today = date.today()
    horizon = today + timedelta(days=days)

    stmt = select(Personnel).where(
        Personnel.dismiss_date.is_(None),
        Personnel.contract_end.is_not(None),
        Personnel.contract_end >= today,
        Personnel.contract_end <= horizon,
    )
    scope = await _scope_for(db, user, unit_id)
    if scope is not None:
        stmt = stmt.where(Personnel.unit_id.in_(scope))

    stmt = stmt.order_by(Personnel.contract_end)
    res = await db.execute(stmt)
    rows = list(res.scalars().all())

    if format == "pdf":
        data = report_pdf.contracts_expiring_pdf(rows, days)
    else:
        data = report_excel.contracts_expiring_xlsx(rows, days)
    return _resp(data, mime, f"contracts_expiring.{ext}")
