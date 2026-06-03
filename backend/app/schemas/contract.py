from datetime import date

from pydantic import BaseModel, ConfigDict

from app.core.enums import ContractType


class ContractBase(BaseModel):
    contract_type: ContractType
    start_date: date
    end_date: date | None = None
    order_number: str | None = None


class ContractCreate(ContractBase):
    pass


class ContractOut(ContractBase):
    id: int
    personnel_id: int
    is_current: bool

    model_config = ConfigDict(from_attributes=True)
