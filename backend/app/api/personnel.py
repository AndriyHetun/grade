from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import (
    ClearanceLevel,
    EventType,
    MilitaryRank,
    PersonnelCategory,
    PersonnelStatus,
    UserRole,
)
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.personnel import Personnel
from app.models.user import User
from app.schemas.personnel import (
    PersonnelCreate,
    PersonnelListItem,
    PersonnelOut,
    PersonnelPage,
    PersonnelStatusUpdate,
    PersonnelUpdate,
)
from app.services.personnel import add_event, handle_status_change
from app.services.position import refresh_position_occupied
from app.services.unit import get_descendant_unit_ids

router = APIRouter(prefix="/api/personnel", tags=["Personnel"])


def _list_item(p: Personnel) -> PersonnelListItem:
    return PersonnelListItem(
        id=p.id,
        last_name=p.last_name,
        first_name=p.first_name,
        middle_name=p.middle_name,
        rank=p.rank,
        unit_id=p.unit_id,
        unit_name=p.unit.name if p.unit else None,
        position_id=p.position_id,
        position_title=p.position.title if p.position else None,
        status=p.status,
        category=p.category,
        contract_end=p.contract_end,
        clearance_level=p.clearance_level,
        clearance_expires=p.clearance_expires,
        vos_code=p.vos_code,
        shpk_code=p.shpk_code,
    )


def _full(p: Personnel) -> PersonnelOut:
    return PersonnelOut(
        id=p.id,
        last_name=p.last_name,
        first_name=p.first_name,
        middle_name=p.middle_name,
        birth_date=p.birth_date,
        gender=p.gender,
        tax_number=p.tax_number,
        address=p.address,
        phone=p.phone,
        email=p.email,
        emergency_contact=p.emergency_contact,
        military_id=p.military_id,
        vos_code=p.vos_code,
        shpk_code=p.shpk_code,
        rank=p.rank,
        unit_id=p.unit_id,
        position_id=p.position_id,
        clearance_level=p.clearance_level,
        clearance_expires=p.clearance_expires,
        education=p.education,
        graduation_year=p.graduation_year,
        status=p.status,
        category=p.category,
        contract_start=p.contract_start,
        contract_end=p.contract_end,
        contract_type=p.contract_type,
        hire_date=p.hire_date,
        dismiss_date=p.dismiss_date,
        unit_name=p.unit.name if p.unit else None,
        position_title=p.position.title if p.position else None,
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


async def _ensure_commander_unit_scope(
    db: AsyncSession,
    user: User,
    unit_id: int | None,
) -> None:
    if user.role != UserRole.COMMANDER or user.unit_id is None:
        return
    if unit_id is None:
        raise HTTPException(400, "Для начальника потрібно вказати підрозділ")
    scope = await get_descendant_unit_ids(db, user.unit_id)
    if unit_id not in scope:
        raise HTTPException(403, "Підрозділ поза вашим доступом")


SORT_COLUMNS = {
    "last_name": Personnel.last_name,
    "first_name": Personnel.first_name,
    "rank": Personnel.rank,
    "status": Personnel.status,
    "category": Personnel.category,
    "unit": Personnel.unit_id,
    "contract_end": Personnel.contract_end,
    "clearance": Personnel.clearance_level,
}


@router.get("", response_model=PersonnelPage)
async def list_personnel(
    unit_id: int | None = Query(None),
    status: PersonnelStatus | None = Query(None),
    category: PersonnelCategory | None = Query(None),
    rank: MilitaryRank | None = Query(None),
    clearance_level: ClearanceLevel | None = Query(None),
    contract_days: int | None = Query(None, ge=0, description="Контракт завершується протягом N днів"),
    search: str | None = Query(None),
    sort_by: str = Query("last_name"),
    sort_dir: str = Query("asc", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> PersonnelPage:
    stmt = select(Personnel).where(Personnel.dismiss_date.is_(None))

    if user.role == UserRole.COMMANDER and user.unit_id is not None:
        scope_ids = await get_descendant_unit_ids(db, user.unit_id)
        stmt = stmt.where(Personnel.unit_id.in_(scope_ids))

    if unit_id is not None:
        scope_ids = await get_descendant_unit_ids(db, unit_id)
        stmt = stmt.where(Personnel.unit_id.in_(scope_ids))
    if status is not None:
        stmt = stmt.where(Personnel.status == status)
    if category is not None:
        stmt = stmt.where(Personnel.category == category)
    if rank is not None:
        stmt = stmt.where(Personnel.rank == rank)
    if clearance_level is not None:
        stmt = stmt.where(Personnel.clearance_level == clearance_level)
    if contract_days is not None:
        from datetime import timedelta

        today = date.today()
        stmt = stmt.where(
            Personnel.contract_end.is_not(None),
            Personnel.contract_end <= today + timedelta(days=contract_days),
        )
    if search:
        like = f"%{search}%"
        stmt = stmt.where(
            or_(
                Personnel.last_name.ilike(like),
                Personnel.first_name.ilike(like),
                Personnel.middle_name.ilike(like),
            )
        )

    count_q = await db.execute(select(func.count()).select_from(stmt.subquery()))
    total = count_q.scalar_one() or 0

    sort_col = SORT_COLUMNS.get(sort_by, Personnel.last_name)
    order = sort_col.desc() if sort_dir == "desc" else sort_col.asc()
    # Вторинне сортування за ПІБ для стабільного порядку.
    stmt = stmt.order_by(order, Personnel.last_name, Personnel.first_name)
    stmt = stmt.offset((page - 1) * size).limit(size)
    rows = await db.execute(stmt)
    items = [_list_item(p) for p in rows.scalars().all()]

    return PersonnelPage(items=items, total=total, page=page, size=size)


@router.post("", response_model=PersonnelOut, status_code=201)
async def create_personnel(
    payload: PersonnelCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER, UserRole.COMMANDER)),
) -> PersonnelOut:
    await _ensure_commander_unit_scope(db, user, payload.unit_id)
    p = Personnel(**payload.model_dump())
    db.add(p)
    await db.flush()
    if p.position_id:
        await refresh_position_occupied(db, p.position_id)
    await add_event(
        db,
        p.id,
        EventType.HIRED,
        f"Прийнято на службу: {p.rank.value} {p.last_name} {p.first_name}",
        new_value={"rank": p.rank.value, "unit_id": p.unit_id, "position_id": p.position_id},
        created_by_id=user.id,
    )
    await db.commit()
    await db.refresh(p)
    return _full(p)


@router.get("/{personnel_id}", response_model=PersonnelOut)
async def get_one(
    personnel_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> PersonnelOut:
    p = await db.get(Personnel, personnel_id)
    if not p:
        raise HTTPException(404, "Особу не знайдено")
    if user.role == UserRole.COMMANDER and user.unit_id is not None:
        scope = await get_descendant_unit_ids(db, user.unit_id)
        if p.unit_id not in scope:
            raise HTTPException(403, "Доступ обмежено")
    return _full(p)


@router.put("/{personnel_id}", response_model=PersonnelOut)
async def update_personnel(
    personnel_id: int,
    payload: PersonnelUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER, UserRole.COMMANDER)),
) -> PersonnelOut:
    p = await db.get(Personnel, personnel_id)
    if not p:
        raise HTTPException(404, "Особу не знайдено")
    await _ensure_commander_unit_scope(db, user, p.unit_id)

    data = payload.model_dump(exclude_unset=True)
    if "unit_id" in data:
        await _ensure_commander_unit_scope(db, user, data["unit_id"])
    old_unit_id = p.unit_id
    old_position_id = p.position_id
    old_rank = p.rank
    old_status = p.status

    new_status = data.pop("status", None)

    for k, v in data.items():
        setattr(p, k, v)

    if old_position_id and old_position_id != p.position_id:
        await refresh_position_occupied(db, old_position_id)
    if p.position_id and p.position_id != old_position_id:
        await refresh_position_occupied(db, p.position_id)

    if old_unit_id != p.unit_id or old_position_id != p.position_id:
        await add_event(
            db,
            p.id,
            EventType.TRANSFERRED,
            "Переведено: змінено підрозділ/посаду",
            old_value={"unit_id": old_unit_id, "position_id": old_position_id},
            new_value={"unit_id": p.unit_id, "position_id": p.position_id},
            created_by_id=user.id,
        )

    if old_rank != p.rank:
        await add_event(
            db,
            p.id,
            EventType.PROMOTED,
            f"Зміна звання: {old_rank.value} → {p.rank.value}",
            old_value={"rank": old_rank.value},
            new_value={"rank": p.rank.value},
            created_by_id=user.id,
        )

    if new_status is not None and new_status != old_status:
        await handle_status_change(db, p, new_status, user.id)

    await db.commit()
    await db.refresh(p)
    return _full(p)


@router.delete("/{personnel_id}", status_code=204)
async def soft_delete_personnel(
    personnel_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN)),
) -> None:
    p = await db.get(Personnel, personnel_id)
    if not p:
        raise HTTPException(404, "Особу не знайдено")
    old_pos = p.position_id
    p.dismiss_date = date.today()
    p.position_id = None
    if old_pos:
        await refresh_position_occupied(db, old_pos)
    await add_event(
        db, p.id, EventType.DISMISSED,
        "Звільнення з військової служби",
        new_value={"dismiss_date": str(p.dismiss_date)},
        created_by_id=user.id,
    )
    await db.commit()


@router.patch("/{personnel_id}/status", response_model=PersonnelOut)
async def patch_status(
    personnel_id: int,
    payload: PersonnelStatusUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> PersonnelOut:
    p = await db.get(Personnel, personnel_id)
    if not p:
        raise HTTPException(404, "Особу не знайдено")
    await handle_status_change(db, p, payload.status, user.id)
    await db.commit()
    await db.refresh(p)
    return _full(p)
