from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict

from app.core.enums import UnitType


class UnitBase(BaseModel):
    name: str
    short_name: str | None = None
    parent_id: int | None = None
    unit_type: UnitType = UnitType.DEPARTMENT
    commander_name: str | None = None
    staff_count: int = 0


class UnitCreate(UnitBase):
    pass


class UnitUpdate(BaseModel):
    name: str | None = None
    short_name: str | None = None
    parent_id: int | None = None
    unit_type: UnitType | None = None
    commander_name: str | None = None
    staff_count: int | None = None


class UnitOut(UnitBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class UnitTreeNode(UnitOut):
    children: List["UnitTreeNode"] = []


class UnitStaffingByStatus(BaseModel):
    ACTIVE: int = 0
    ON_LEAVE: int = 0
    DETACHED: int = 0
    SICK: int = 0


class UnitStaffingOut(BaseModel):
    unit_id: int
    unit_name: str
    staff_count: int
    actual_count: int
    percentage: float
    by_status: UnitStaffingByStatus


UnitTreeNode.model_rebuild()
