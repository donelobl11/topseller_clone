from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Tuple
from uuid import uuid4
import hashlib
from datetime import datetime
from core.models import User  # путь к модели User
from core.models import RefreshToken
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from jose import jwt, ExpiredSignatureError, JWTError
from passlib.context import CryptContext
from config import settings
from fastapi import HTTPException, Request, status

def create_access_token(subject: str, extra_claims: Dict[str, Any] | None = None) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.access.TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": str(subject),
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    if extra_claims:
        payload.update(extra_claims)
    token = jwt.encode(payload, settings.access.SECRET_KEY, algorithm=settings.access.ALGORITHM)
    return token

def get_payload_from_token_from_headers(request: Request) -> dict:
    """
    Извлекает токен из Authorization-заголовка, 
    проверяет подпись, срок действия, тип.
    Возвращает декодированный payload.
    """
    expected_type = "access"
    auth_header = request.headers.get("authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing token")

    token = auth_header.split(" ")[1]

    try:
        payload = jwt.decode(
            token,
            settings.access.SECRET_KEY,
            algorithms=[settings.access.ALGORITHM],
        )
    except ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has expired")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    # Дополнительная проверка типа токена (например "access")
    token_type = payload.get("type")
    if expected_type and token_type != expected_type:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")

    # Можно проверить время вручную, если надо:
    exp = payload.get("exp")
    if exp is None or datetime.now(timezone.utc).timestamp() > exp:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")

    return payload


def create_refresh_token(subject: str):
    now = datetime.utcnow()
    jti = str(uuid4())
    expires_at = now + timedelta(days=settings.refresh.TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": str(subject),
        "type": "refresh",
        "jti": jti,
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
    }
    token = jwt.encode(payload, settings.refresh.SECRET_KEY, algorithm=settings.refresh.ALGORITHM)
    return token, jti, expires_at

def hash_refresh_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode()).hexdigest()

def decode_refresh_token(token: str) -> str:
    payload = jwt.decode(token, settings.refresh.SECRET_KEY, algorithms=[settings.refresh.ALGORITHM])
    return payload.get("jti")


async def store_refresh_token(
    session: AsyncSession,
    user_id: int,
    jti: str,
    token: str,
    expires_at: datetime,
    user_agent: str | None = None,
    ip: str | None = None,
) -> RefreshToken:

    hashed_token = hash_refresh_token(token)

    rt = RefreshToken(
        user_id=user_id,
        jti=jti,
        hashed_token=hashed_token,
        expires_at=expires_at,
        user_agent=user_agent,
        ip=ip,
    )

    session.add(rt)
    await session.commit()
    await session.refresh(rt)
    return rt

async def verify_jti(session: AsyncSession, jti: str) -> RefreshToken:
    result = await session.execute(select(RefreshToken).where(RefreshToken.jti == jti))
    old_token = result.scalar_one_or_none()
    return old_token

async def revoke_refresh_token(db: AsyncSession, jti: str):
    result = await db.execute(select(RefreshToken).where(RefreshToken.jti == jti))
    rt = result.scalar_one_or_none()
    if not rt:
        return
    rt.revoked_at = datetime.utcnow()
    db.add(rt)
    await db.commit()