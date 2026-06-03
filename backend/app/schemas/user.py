from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.core.enums import UserRole


class UserBase(BaseModel):
    username: str
    full_name: str
    role: UserRole
    unit_id: int | None = None
    active: bool = True


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: str | None = None
    role: UserRole | None = None
    unit_id: int | None = None
    active: bool | None = None
    password: str | None = None


class UserOut(UserBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
