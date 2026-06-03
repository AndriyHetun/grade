from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from app.core.enums import EventType


class EventBase(BaseModel):
    event_type: EventType
    description: str
    old_value: str | None = None
    new_value: str | None = None
    order_number: str | None = None
    event_date: date


class EventCreate(EventBase):
    pass


class EventOut(EventBase):
    id: int
    personnel_id: int
    created_by_name: str | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
