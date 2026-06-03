from datetime import date

from pydantic import BaseModel, ConfigDict

from app.core.enums import AbsenceType


class AbsenceBase(BaseModel):
    type: AbsenceType
    start_date: date
    end_date: date
    reason: str | None = None
    order_number: str | None = None
    approved_by: str | None = None


class AbsenceCreate(AbsenceBase):
    pass


class AbsenceUpdate(BaseModel):
    type: AbsenceType | None = None
    start_date: date | None = None
    end_date: date | None = None
    reason: str | None = None
    order_number: str | None = None
    approved_by: str | None = None


class AbsenceOut(AbsenceBase):
    id: int
    personnel_id: int
    personnel_name: str | None = None
    unit_id: int | None = None
    unit_name: str | None = None

    model_config = ConfigDict(from_attributes=True)


class CalendarEvent(BaseModel):
    id: int
    title: str
    start: date
    end: date
    type: AbsenceType
    personnel_id: int
