from __future__ import annotations

import uuid
from fastapi import Cookie, Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User, UserRole
from app.schemas.token import TokenPayload

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login", auto_error=False)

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
    if token:
        return await get_current_user(db=db, token=token)

    try:
        guest_uuid = uuid.UUID(x_guest_id or guest_cookie or "")
    except ValueError:
        raise HTTPException(status_code=401, detail="A valid guest workspace ID is required")

    guest_email = f"guest_{guest_uuid}@guest.bilimcards.local"
    query = select(User).where(User.email == guest_email)
    guest_user = await db.scalar(query)
    if guest_user is None:
        await db.execute(
            insert(User)
            .values(
                email=guest_email,
                username=f"guest_{uuid.uuid4().hex}",
                password_hash="!",
                role=UserRole.student,
                preferred_language="ru",
            )
            .on_conflict_do_nothing(index_elements=[User.email])
        )
        await db.commit()
        guest_user = (await db.scalars(query)).one()
    return guest_user
