from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, PasswordChangeRequest
from app.services.auth import authenticate

router = APIRouter(prefix="/api/auth", tags=["Auth"])


def _password_age_days(user: User) -> int:
    changed = user.password_changed_at
    if changed.tzinfo is None:
        changed = changed.replace(tzinfo=timezone.utc)
    delta = datetime.now(timezone.utc) - changed
    return delta.days


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> LoginResponse:
    user = await authenticate(db, payload.username, payload.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невірний логін або пароль",
        )
    age = _password_age_days(user)
    max_age = settings.PASSWORD_MAX_AGE_DAYS
    expired = age >= max_age
    days_left = max(0, max_age - age)

    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return LoginResponse(
        access_token=token,
        user_id=user.id,
        full_name=user.full_name,
        role=user.role,
        unit_id=user.unit_id,
        password_expired=expired,
        password_days_left=days_left,
    )


@router.post("/change-password", status_code=204)
async def change_password(
    payload: PasswordChangeRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    if not verify_password(payload.old_password, user.password):
        raise HTTPException(400, "Поточний пароль невірний")
    if len(payload.new_password) < 6:
        raise HTTPException(400, "Новий пароль має містити щонайменше 6 символів")
    if verify_password(payload.new_password, user.password):
        raise HTTPException(400, "Новий пароль має відрізнятися від поточного")
    user.password = hash_password(payload.new_password)
    user.password_changed_at = datetime.now(timezone.utc)
    await db.commit()
