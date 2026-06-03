from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import PersonnelStatus
from app.models.personnel import Personnel
from app.models.personnel_event import PersonnelEvent
from app.models.unit import Unit
from app.schemas.dashboard import DashboardStats, RecentEvent, UnitStaffingSummary
from app.services.unit import get_descendant_unit_ids


async def compute_stats(db: AsyncSession, scope_unit_id: int | None = None) -> DashboardStats:
    today = date.today()
    horizon = today + timedelta(days=30)

    unit_ids: list[int] | None = None
    if scope_unit_id is not None:
        unit_ids = await get_descendant_unit_ids(db, scope_unit_id)

    base_q = select(Personnel).where(Personnel.dismiss_date.is_(None))
    if unit_ids is not None:
        base_q = base_q.where(Personnel.unit_id.in_(unit_ids))

    total_q = await db.execute(
        select(func.count()).select_from(base_q.subquery())
    )
    total = total_q.scalar_one() or 0

    status_q = (
        select(Personnel.status, func.count(Personnel.id))
        .where(Personnel.dismiss_date.is_(None))
        .group_by(Personnel.status)
    )
    if unit_ids is not None:
        status_q = status_q.where(Personnel.unit_id.in_(unit_ids))
    rows = await db.execute(status_q)
    by_status: dict[str, int] = {s.value: 0 for s in PersonnelStatus}
    for s, c in rows.all():
        by_status[s.value] = c

    rank_q = (
        select(Personnel.rank, func.count(Personnel.id))
        .where(Personnel.dismiss_date.is_(None))
        .group_by(Personnel.rank)
    )
    if unit_ids is not None:
        rank_q = rank_q.where(Personnel.unit_id.in_(unit_ids))
    rrows = await db.execute(rank_q)
    by_rank: dict[str, int] = {}
    for r, c in rrows.all():
        by_rank[r.value] = c

    contracts_q = select(func.count(Personnel.id)).where(
        Personnel.dismiss_date.is_(None),
        Personnel.contract_end.is_not(None),
        Personnel.contract_end >= today,
        Personnel.contract_end <= horizon,
    )
    if unit_ids is not None:
        contracts_q = contracts_q.where(Personnel.unit_id.in_(unit_ids))
    contracts_expiring = (await db.execute(contracts_q)).scalar_one() or 0

    clearance_q = select(func.count(Personnel.id)).where(
        Personnel.dismiss_date.is_(None),
        Personnel.clearance_expires.is_not(None),
        Personnel.clearance_expires >= today,
        Personnel.clearance_expires <= horizon,
    )
    if unit_ids is not None:
        clearance_q = clearance_q.where(Personnel.unit_id.in_(unit_ids))
    clearance_expiring = (await db.execute(clearance_q)).scalar_one() or 0

    units_res = await db.execute(select(Unit).order_by(Unit.name))
    units = list(units_res.scalars().all())

    units_staffing: list[UnitStaffingSummary] = []
    total_staff_sum = 0
    total_actual_sum = 0
    for u in units:
        if scope_unit_id is not None and u.id not in (unit_ids or []):
            continue
        descendant_ids = await get_descendant_unit_ids(db, u.id)
        actual_q = await db.execute(
            select(func.count(Personnel.id)).where(
                Personnel.unit_id.in_(descendant_ids),
                Personnel.dismiss_date.is_(None),
            )
        )
        actual = actual_q.scalar_one() or 0
        staff_q = await db.execute(
            select(func.coalesce(func.sum(Unit.staff_count), 0)).where(
                Unit.id.in_(descendant_ids)
            )
        )
        staff = staff_q.scalar_one() or 0
        pct = (actual / staff * 100.0) if staff else 0.0
        units_staffing.append(
            UnitStaffingSummary(
                unit_id=u.id,
                unit_name=u.short_name or u.name,
                unit_type=u.unit_type.value,
                staff_count=staff,
                actual_count=actual,
                percent=round(pct, 1),
            )
        )
        if u.parent_id is None:
            total_staff_sum += staff
            total_actual_sum += actual

    overall_pct = (
        (total_actual_sum / total_staff_sum * 100.0) if total_staff_sum else 0.0
    )

    ev_q = (
        select(PersonnelEvent, Personnel)
        .join(Personnel, Personnel.id == PersonnelEvent.personnel_id)
        .order_by(PersonnelEvent.created_at.desc())
        .limit(5)
    )
    if unit_ids is not None:
        ev_q = ev_q.where(Personnel.unit_id.in_(unit_ids))
    ev_rows = await db.execute(ev_q)
    recent: list[RecentEvent] = []
    for ev, p in ev_rows.all():
        recent.append(
            RecentEvent(
                id=ev.id,
                event_type=ev.event_type.value,
                description=ev.description,
                event_date=str(ev.event_date),
                personnel_name=f"{p.rank.value} {p.last_name} {p.first_name[:1]}.",
            )
        )

    return DashboardStats(
        total_personnel=total,
        by_status=by_status,
        by_rank=by_rank,
        staffing_percent=round(overall_pct, 1),
        contracts_expiring=contracts_expiring,
        clearance_expiring=clearance_expiring,
        units_staffing=units_staffing,
        recent_events=recent,
    )
