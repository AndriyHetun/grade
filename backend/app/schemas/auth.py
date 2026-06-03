from pydantic import BaseModel

from app.core.enums import UserRole


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    full_name: str
    role: UserRole
    unit_id: int | None = None
    password_expired: bool = False
    password_days_left: int = 0


class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str
