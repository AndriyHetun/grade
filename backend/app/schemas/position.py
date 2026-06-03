from pydantic import BaseModel, ConfigDict

from app.core.enums import MilitaryRank


class PositionBase(BaseModel):
    unit_id: int
    title: str
    rank_min: MilitaryRank
    rank_max: MilitaryRank
    count: int = 1


class PositionCreate(PositionBase):
    pass


class PositionUpdate(BaseModel):
    title: str | None = None
    rank_min: MilitaryRank | None = None
    rank_max: MilitaryRank | None = None
    count: int | None = None


class PositionOut(PositionBase):
    id: int
    is_occupied: bool

    model_config = ConfigDict(from_attributes=True)
