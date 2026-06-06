from fastapi import APIRouter, Depends, Response, Request, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from config import settings
from core.models import db_helper
from core.schemas.auth import LoginRequest
from core.crud.users import create_or_update_user
from core.crud.tokens_utils import create_access_token, get_payload_from_token_from_headers, create_refresh_token, store_refresh_token
import base64
import httpx
from typing import Annotated
import aiohttp
router = APIRouter(tags=["Authentication"])

@router.post("/login")
async def get_moysklad_token(request: Request, data: LoginRequest, response: Response, session: AsyncSession = Depends(db_helper.session_getter)):
    credentials = f"{data.login}:{data.password}"
    credentials_base64 = base64.b64encode(
        credentials.encode("utf-8")
    ).decode("utf-8")
    headers = {
        "Authorization": f"Basic {credentials_base64}",
        "Accept-Encoding": "gzip",
    }

    url = "https://api.moysklad.ru/api/remap/1.2/entity/product?limit=1"

    try:
        async with aiohttp.ClientSession() as client:
            async with client.get(url, headers=headers) as api_response:

                # print("STATUS:", api_response.status)

                text = await api_response.text()
                # print("RESPONSE TEXT:", text[:300])

                if api_response.status == 200:
                    api_data = await api_response.json()
                    product = api_data["rows"][0] if api_data.get("rows") else None

                elif api_response.status == 401:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Invalid login or password"
                    )

                else:
                    raise HTTPException(
                        status_code=api_response.status,
                        detail=f"MoySklad error: {text}"
                    )

    except HTTPException:
        raise  # ← ВАЖНО

    except Exception as e:
        print("ERROR:", str(e))
        raise HTTPException(status_code=500, detail=str(e))


    try:
        user = await create_or_update_user(
            session=session,
            login=data.login,
            credentials_base64=credentials_base64,
            token="Тут якобы токен мойсклад"
        )
    except Exception as e:
        print("ERROR in create_or_update_user:", str(e))
        raise

    access_token = create_access_token(subject=str(data.login))
    refresh_token, jti, expires_at = create_refresh_token(subject=str(data.login))
    ua = request.headers.get("user-agent")
    ip = request.client.host if request.client else None
    await store_refresh_token(
        session, user_id=user.id, jti=jti, token=refresh_token, expires_at=expires_at, user_agent=ua, ip=ip
    )

    max_age = settings.refresh.TOKEN_EXPIRE_DAYS * 24 * 60 * 60
    response.set_cookie(
        key=settings.refresh.TOKEN_COOKIE_NAME,
        value=refresh_token,
        httponly=settings.refresh.COOKIE_HTTPONLY,
        samesite=settings.refresh.COOKIE_SAMESITE,
        secure=settings.refresh.COOKIE_SECURE,
        max_age=max_age,
        path="/"
    )

    return {
        "token": access_token,
        "moyskladtoken": "Тут якобы токен мойсклад"
    }

from core.crud.tokens_utils import get_payload_from_token_from_headers

@router.get("/check-connection")
async def check_site_access(request: Request, session: AsyncSession = Depends(db_helper.session_getter)):
    payload = get_payload_from_token_from_headers(request=request)
    print(payload)
    return payload
