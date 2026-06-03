from datetime import date, datetime
from typing import List

from pydantic import BaseModel, ConfigDict

from app.core.enums import (
    ClearanceLevel,
    ContractType,
    MilitaryRank,
    PersonnelCategory,
    PersonnelStatus,
)


class PersonnelBase(BaseModel):
    last_name: str
    first_name: str
    middle_name: str | None = None
    birth_date: date | None = None
    gender: str | None = None
    tax_number: str | None = None
    address: str | None = None
    phone: str | None = None
    email: str | None = None
    emergency_contact: str | None = None

    military_id: str | None = None
    vos_code: str | None = None
    shpk_code: str | None = None
    rank: MilitaryRank
    unit_id: int | None = None
    position_id: int | None = None

    clearance_level: ClearanceLevel = ClearanceLevel.NONE
    clearance_expires: date | None = None

    education: str | None = None
    graduation_year: int | None = None

    status: PersonnelStatus = PersonnelStatus.ACTIVE
    category: PersonnelCategory = PersonnelCategory.PERMANENT

    contract_start: date | None = None
    contract_end: date | None = None
    contract_type: ContractType | None = None

    hire_date: date | None = None
    dismiss_date: date | None = None


class PersonnelCreate(PersonnelBase):
    pass


class PersonnelUpdate(BaseModel):
    last_name: str | None = None
    first_name: str | None = None
    middle_name: str | None = None
    birth_date: date | None = None
    gender: str | None = None
    tax_number: str | None = None
    address: str | None = None
    phone: str | None = None
    email: str | None = None
    emergency_contact: str | None = None
    military_id: str | None = None
    vos_code: str | None = None
    shpk_code: str | None = None
    rank: MilitaryRank | None = None
    unit_id: int | None = None
    position_id: int | None = None
    clearance_level: ClearanceLevel | None = None
    clearance_expires: date | None = None
    education: str | None = None
    graduation_year: int | None = None
    status: PersonnelStatus | None = None
    category: PersonnelCategory | None = None
    contract_start: date | None = None
    contract_end: date | None = None
    contract_type: ContractType | None = None
    hire_date: date | None = None
    dismiss_date: date | None = None


class PersonnelStatusUpdate(BaseModel):
    status: PersonnelStatus


class PersonnelListItem(BaseModel):
    id: int
    last_name: str
    first_name: str
    middle_name: str | None = None
    rank: MilitaryRank
    unit_id: int | None = None
    unit_name: str | None = None
    position_id: int | None = None
    position_title: str | None = None
    status: PersonnelStatus
    category: PersonnelCategory
    contract_end: date | None = None
    clearance_level: ClearanceLevel
    clearance_expires: date | None = None
    vos_code: str | None = None
    shpk_code: str | None = None

    model_config = ConfigDict(from_attributes=True)


class PersonnelOut(PersonnelBase):
    id: int
    unit_name: str | None = None
    position_title: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PersonnelPage(BaseModel):
    items: List[PersonnelListItem]
    total: int
    page: int
    size: int
