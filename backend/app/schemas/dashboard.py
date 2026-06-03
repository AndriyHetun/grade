from typing import Dict, List

from pydantic import BaseModel


class UnitStaffingSummary(BaseModel):
    unit_id: int
    unit_name: str
    unit_type: str
    staff_count: int
    actual_count: int
    percent: float


class RecentEvent(BaseModel):
    id: int
    event_type: str
    description: str
    event_date: str
    personnel_name: str


class DashboardStats(BaseModel):
    total_personnel: int
    by_status: Dict[str, int]
    by_rank: Dict[str, int]
    staffing_percent: float
    contracts_expiring: int
    clearance_expiring: int
    units_staffing: List[UnitStaffingSummary]
    recent_events: List[RecentEvent] = []
