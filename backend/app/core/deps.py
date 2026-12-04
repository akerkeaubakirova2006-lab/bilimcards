from __future__ import annotations

import uuid
from fastapi import Cookie, Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.schemas.token import TokenPayload
from app.services.seed_service import ensure_user_starter_decks

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login", auto_error=False)

DEFAULT_GUEST_ID = "00000000-0000-4000-8000-000000000001"


async def get_optional_current_user(
    db: AsyncSession = Depends(get_db),
    token: str | None = Depends(oauth2_scheme),
) -> User | None:
    if not token:
        return None
    try:
        secret_key = getattr(settings, "JWT_SECRET_KEY", getattr(settings, "JWT_SECRET", "super-secret"))
        payload = jwt.decode(token, secret_key, algorithms=[settings.JWT_ALGORITHM])
        user_id: str | None = payload.get("sub")
        if user_id is None:
            return None
        token_data = TokenPayload(sub=user_id)
        query = select(User).where(User.id == token_data.sub)
        result = await db.execute(query)
        return result.scalars().first()
    except Exception:
        return None


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str | None = Depends(oauth2_scheme),
) -> User:
    user = await get_optional_current_user(db=db, token=token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def _normalize_guest_id(raw_id: str | None) -> str:
    if not raw_id:
        return DEFAULT_GUEST_ID
    try:
        return str(uuid.UUID(raw_id.strip()))
    except ValueError:
        return DEFAULT_GUEST_ID


async def get_workspace_user(
    db: AsyncSession = Depends(get_db),
    token: str | None = Depends(oauth2_scheme),
    x_guest_id: str | None = Header(default=None, alias="X-Guest-Id"),
    guest_cookie: str | None = Cookie(default=None, alias="bilimcards_guest_id"),
) -> User:
    """
    Returns the authenticated user if a valid Bearer token is present,
    otherwise gets or creates a persistent guest workspace user identified by
    X-Guest-Id header or bilimcards_guest_id cookie.
    """
    auth_user = await get_optional_current_user(db=db, token=token)
    if auth_user:
        await ensure_user_starter_decks(db, auth_user)
        return auth_user

    guest_uuid = _normalize_guest_id(x_guest_id or guest_cookie)
    guest_email = f"guest_{guest_uuid}@guest.bilimcards.local"
    guest_username = f"guest_{guest_uuid[:8]}"

    result = await db.execute(select(User).where(User.email == guest_email))
    guest_user = result.scalars().first()
    if not guest_user:
        guest_user = User(
            email=guest_email,
            username=guest_username,
            password_hash=get_password_hash("guest-workspace-locked"),
            role=UserRole.student,
            preferred_language="ru",
            xp=0,
            level=1,
            settings={},
        )
        db.add(guest_user)
        await db.flush()

    await ensure_user_starter_decks(db, guest_user)
    return guest_user
