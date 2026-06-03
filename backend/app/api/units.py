from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.unit import Unit
from app.models.user import User
from app.schemas.unit import (
    UnitCreate,
    UnitOut,
    UnitStaffingOut,
    UnitTreeNode,
    UnitUpdate,
)
from app.services.unit import (
    get_descendant_unit_ids,
    get_scoped_units_flat,
    get_scoped_units_tree,
    get_unit_staffing,
    get_units_flat,
    get_units_tree,
)

router = APIRouter(prefix="/api/units", tags=["Units"])


@router.get("", response_model=list[UnitTreeNode])
async def units_tree(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[UnitTreeNode]:
    if user.role == UserRole.COMMANDER and user.unit_id is not None:
        return await get_scoped_units_tree(db, user.unit_id)
    return await get_units_tree(db)


@router.get("/flat", response_model=list[UnitOut])
async def units_flat(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[UnitOut]:
    if user.role == UserRole.COMMANDER and user.unit_id is not None:
        return [UnitOut.model_validate(u) for u in await get_scoped_units_flat(db, user.unit_id)]
    return [UnitOut.model_validate(u) for u in await get_units_flat(db)]


@router.post("", response_model=UnitOut, status_code=201)
async def create_unit(
    payload: UnitCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> UnitOut:
    unit = Unit(**payload.model_dump())
    db.add(unit)
    await db.commit()
    await db.refresh(unit)
    return UnitOut.model_validate(unit)


@router.put("/{unit_id}", response_model=UnitOut)
async def update_unit(
    unit_id: int,
    payload: UnitUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> UnitOut:
    unit = await db.get(Unit, unit_id)
    if not unit:
        raise HTTPException(404, "Підрозділ не знайдено")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(unit, k, v)
    await db.commit()
    await db.refresh(unit)
    return UnitOut.model_validate(unit)


@router.delete("/{unit_id}", status_code=204)
async def delete_unit(
    unit_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
) -> None:
    unit = await db.get(Unit, unit_id)
    if not unit:
        raise HTTPException(404, "Підрозділ не знайдено")
    await db.delete(unit)
    await db.commit()


@router.get("/{unit_id}/staffing", response_model=UnitStaffingOut)
async def unit_staffing(
    unit_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> UnitStaffingOut:
    if user.role == UserRole.COMMANDER and user.unit_id is not None:
        scope = await get_descendant_unit_ids(db, user.unit_id)
        if unit_id not in scope:
            raise HTTPException(403, "Підрозділ поза вашим доступом")
    try:
        return await get_unit_staffing(db, unit_id)
    except ValueError as e:
        raise HTTPException(404, str(e))
