from fastapi import APIRouter, Depends, Response, Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from config import settings
from core.services.db_session_maker import db_helper
from core.schemas.auth import LoginRequest
from core.schemas.store import ShopOzonUpdate
from core.crud.users import create_or_update_user, get_id_user
from core.services.tokens import create_access_token, get_payload_from_token_from_headers, create_refresh_token, store_refresh_token
from core.crud.stores import get_all_shops, create_store, update_shop, delete_shop, get_shop_by_id, update_shop_toogle
import base64
import httpx
from typing import Annotated
router = APIRouter(tags=["Stores"])


@router.get("/all")
async def get_all_stores(
    request: Request, 
    session: AsyncSession = Depends(db_helper.session_getter)
):
    
    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    all_shops = await get_all_shops(session=session, user_id=user_id)

    return all_shops

@router.get("/create")
async def create_store_rout(
    request: Request, 
    session: AsyncSession = Depends(db_helper.session_getter)
):
    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    new_shop = await create_store(session=session, user_id=user_id)
    return new_shop


@router.patch("/toggle-active/{shop_id}")
async def toggle_shop_active(
    shop_id: int,
    is_active: bool,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    """
    Активация или деактивация магазина.
    Передайте shop_id и is_active=True|False
    """
    # Получаем user_id из токена
    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    
    # Проверяем, что магазин существует и принадлежит пользователю
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    if not shop or shop.user_id != user_id:
        raise HTTPException(status_code=404, detail="Магазин не найден")

    # Обновляем поле is_active
    
    updated_shop = await update_shop_toogle(session=session, shop_id=shop_id, is_active=is_active)
    if not updated_shop:
        raise HTTPException(status_code=500, detail="Не удалось обновить магазин")

    return updated_shop

@router.patch("/{shop_id}")
async def update_store(
    shop_id: int,
    data: ShopOzonUpdate,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    print("start")
    payload = get_payload_from_token_from_headers(request)
    user_id = await get_id_user(session=session, login=payload['sub'])

    shop = await update_shop(
        session=session,
        shop_id=shop_id,
        user_id=user_id,
        data=data
    )

    return shop


@router.delete("/{shop_id}")
async def delete_store(
    shop_id: int,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    payload = get_payload_from_token_from_headers(request)
    user_id = await get_id_user(session=session, login=payload['sub'])

    # Проверяем владельца
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    if not shop or shop.user_id != user_id:
        raise HTTPException(status_code=404, detail="Магазин не найден")

    success = await delete_shop(session, shop_id)
    if not success:
        raise HTTPException(status_code=500, detail="Ошибка удаления магазина")

    return {"success": True}