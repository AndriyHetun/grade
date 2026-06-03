from typing import List

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.personnel import Personnel
from app.models.unit import Unit
from app.schemas.unit import UnitStaffingByStatus, UnitStaffingOut, UnitTreeNode


def _build_tree(units: List[Unit], parent_id: int | None = None) -> List[UnitTreeNode]:
    nodes: List[UnitTreeNode] = []
    for u in units:
        if u.parent_id == parent_id:
            # Будуємо вузол явно зі скалярних полів, не читаючи relationship
            # `u.children` — інакше Pydantic під час валідації ініціює lazy-load
            # у синхронному контексті й падає з MissingGreenlet.
            node = UnitTreeNode(
                id=u.id,
                name=u.name,
                short_name=u.short_name,
                parent_id=u.parent_id,
                unit_type=u.unit_type,
                commander_name=u.commander_name,
                staff_count=u.staff_count,
                children=_build_tree(units, u.id),
            )
            nodes.append(node)
    return nodes


async def get_units_tree(db: AsyncSession) -> List[UnitTreeNode]:
    result = await db.execute(select(Unit).order_by(Unit.name))
    units = list(result.scalars().all())
    return _build_tree(units, None)


async def get_scoped_units_tree(db: AsyncSession, root_unit_id: int) -> List[UnitTreeNode]:
    unit_ids = set(await get_descendant_unit_ids(db, root_unit_id))
    result = await db.execute(
        select(Unit).where(Unit.id.in_(unit_ids)).order_by(Unit.name)
    )
    units = list(result.scalars().all())
    root = next((u for u in units if u.id == root_unit_id), None)
    return _build_tree(units, root.parent_id if root else None)


async def get_units_flat(db: AsyncSession) -> List[Unit]:
    result = await db.execute(select(Unit).order_by(Unit.name))
    return list(result.scalars().all())


async def get_scoped_units_flat(db: AsyncSession, root_unit_id: int) -> List[Unit]:
    unit_ids = await get_descendant_unit_ids(db, root_unit_id)
    result = await db.execute(
        select(Unit).where(Unit.id.in_(unit_ids)).order_by(Unit.name)
    )
    return list(result.scalars().all())


async def get_descendant_unit_ids(db: AsyncSession, unit_id: int) -> List[int]:
    """Return [unit_id, *all descendants]."""
    result = await db.execute(select(Unit.id, Unit.parent_id))
    rows = list(result.all())
    children_map: dict[int | None, list[int]] = {}
    for uid, pid in rows:
        children_map.setdefault(pid, []).append(uid)

    out: List[int] = []
    stack = [unit_id]
    while stack:
        cur = stack.pop()
        out.append(cur)
        stack.extend(children_map.get(cur, []))
    return out


async def get_unit_staffing(db: AsyncSession, unit_id: int) -> UnitStaffingOut:
    unit = await db.get(Unit, unit_id)
    if not unit:
        raise ValueError(f"Підрозділ {unit_id} не знайдено")

    unit_ids = await get_descendant_unit_ids(db, unit_id)

    actual_q = await db.execute(
        select(func.count(Personnel.id)).where(
            Personnel.unit_id.in_(unit_ids),
            Personnel.dismiss_date.is_(None),
        )
    )
    actual_count = actual_q.scalar_one() or 0

    by_status_q = await db.execute(
        select(Personnel.status, func.count(Personnel.id))
        .where(
            Personnel.unit_id.in_(unit_ids),
            Personnel.dismiss_date.is_(None),
        )
        .group_by(Personnel.status)
    )
    by_status = UnitStaffingByStatus()
    for s, c in by_status_q.all():
        setattr(by_status, s.value, c)

    # Sum of staff_count over all descendant units.
    staff_q = await db.execute(
        select(func.coalesce(func.sum(Unit.staff_count), 0)).where(Unit.id.in_(unit_ids))
    )
    staff_total = staff_q.scalar_one() or 0

    pct = (actual_count / staff_total * 100.0) if staff_total else 0.0

    return UnitStaffingOut(
        unit_id=unit.id,
        unit_name=unit.name,
        staff_count=staff_total,
        actual_count=actual_count,
        percentage=round(pct, 1),
        by_status=by_status,
    )
