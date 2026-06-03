from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import EventType, UserRole
from app.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.contract import Contract
from app.models.personnel import Personnel
from app.models.user import User
from app.schemas.contract import ContractCreate, ContractOut
from app.services.personnel import add_event

router = APIRouter(prefix="/api/personnel", tags=["Contracts"])


@router.get("/{personnel_id}/contracts", response_model=list[ContractOut])
async def list_contracts(
    personnel_id: int,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[ContractOut]:
    res = await db.execute(
        select(Contract)
        .where(Contract.personnel_id == personnel_id)
        .order_by(Contract.start_date.desc())
    )
    return [ContractOut.model_validate(c) for c in res.scalars().all()]


@router.post("/{personnel_id}/contracts", response_model=ContractOut, status_code=201)
async def create_contract(
    personnel_id: int,
    payload: ContractCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles(UserRole.ADMIN, UserRole.HR_OFFICER)),
) -> ContractOut:
    person = await db.get(Personnel, personnel_id)
    if not person:
        raise HTTPException(404, "Особу не знайдено")

    await db.execute(
        update(Contract)
        .where(Contract.personnel_id == personnel_id, Contract.is_current.is_(True))
        .values(is_current=False)
    )

    contract = Contract(
        personnel_id=personnel_id,
        contract_type=payload.contract_type,
        start_date=payload.start_date,
        end_date=payload.end_date,
        order_number=payload.order_number,
        is_current=True,
    )
    db.add(contract)

    person.contract_type = payload.contract_type
    person.contract_start = payload.start_date
    person.contract_end = payload.end_date

    await add_event(
        db,
        personnel_id,
        EventType.CONTRACT,
        f"Підписано контракт ({payload.contract_type.value}) від {payload.start_date}",
        new_value={
            "type": payload.contract_type.value,
            "start": str(payload.start_date),
            "end": str(payload.end_date) if payload.end_date else None,
        },
        order_number=payload.order_number,
        created_by_id=user.id,
    )

    await db.commit()
    await db.refresh(contract)
    return ContractOut.model_validate(contract)
