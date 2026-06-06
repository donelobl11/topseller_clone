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
from core.crud.orders_settings import get_orders_settings_by_shop_id, update_orders_settings_by_shop_id, get_orders_import_settings_by_shop_id, update_orders_import_settings_by_shop_id
router = APIRouter(tags=["Orders-Settings"])


@router.get("/{shop_id}/get-orders-settings")
async def get_orders_settings(
    shop_id: int,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    
    # Получаем user_id из токена
    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    
    # Проверяем, что магазин существует и принадлежит пользователю
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    if not shop or shop.user_id != user_id:
        raise HTTPException(status_code=404, detail="Магазин не найден")
    
    # Получаем все настройки заказов для магазина

    settings_orders = await get_orders_settings_by_shop_id(session, shop_id)
    
    return settings_orders


from core.services.requests.ms_requests import get_all_organizations, get_all_counterparties, get_warehouse_list_moysclad, get_all_projects, get_all_sales_channels, get_all_statuses, main_orders_list_req
@router.get("/get-all-organizations")
async def get_organizations(
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    
    # Проверяем токен
    get_payload_from_token_from_headers(request=request)
    organizations = await get_all_organizations()
    return organizations

@router.post("/get-all-counterparties")
async def get_counterparties(
    request: Request,
    data: dict,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    name= data["name"]
    # Проверяем токен
    get_payload_from_token_from_headers(request=request)
    counterparties = await get_all_counterparties(name)
    return counterparties

@router.get("/get-all-warehouses")
async def get_warehouses(
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    # Проверяем токен
    get_payload_from_token_from_headers(request=request)
    warehouses = await get_warehouse_list_moysclad()
    return warehouses

@router.get("/get-all-projects")
async def get_projects(
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    # Проверяем токен
    get_payload_from_token_from_headers(request=request)
    projects = await get_all_projects()
    return projects

@router.get("/get-all-sales_channels")
async def get_sales_channels(
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    # Проверяем токен
    get_payload_from_token_from_headers(request=request)
    sales_channels = await get_all_sales_channels()
    return sales_channels

@router.get("/get-all-statuses")
async def get_projects(
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    # Проверяем токен
    get_payload_from_token_from_headers(request=request)
    statuses = await get_all_statuses()
    return statuses


@router.put("/{shop_id}/update-orders-settings")
async def change_orders_settings(
    shop_id: int,
    data: dict,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):

    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    if not shop or shop.user_id != user_id:
        raise HTTPException(status_code=404, detail="Магазин не найден")
    
    updated_settings = await update_orders_settings_by_shop_id(
        db=session,
        shop_id=shop_id,
        data=data
    )

    if not updated_settings:
        raise HTTPException(status_code=404, detail="Настройки не найдены")

    return updated_settings

@router.get("/{shop_id}/get-orders-import-settings")
async def get_orders_settings(
    shop_id: int,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    
    # Получаем user_id из токена
    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    
    # Проверяем, что магазин существует и принадлежит пользователю
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    if not shop or shop.user_id != user_id:
        raise HTTPException(status_code=404, detail="Магазин не найден")
    # Получаем все настройки заказов для магазина

    settings_orders = await get_orders_import_settings_by_shop_id(session, shop_id)

    return settings_orders


@router.put("/{shop_id}/update-orders-import-settings")
async def change_orders_settings(
    shop_id: int,
    data: dict,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):

    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    if not shop or shop.user_id != user_id:
        raise HTTPException(status_code=404, detail="Магазин не найден")
    updated_settings = await update_orders_import_settings_by_shop_id(
        db=session,
        shop_id=shop_id,
        data=data
    )

    if not updated_settings:
        raise HTTPException(status_code=404, detail="Настройки не найдены")

    return updated_settings

from core.crud.tasks import create_import_orders_task
import json

from core.crud.tasks import create_update_orders_statuses_task
@router.get("/{shop_id}/start-update-statuses-orders")
async def start_orders_import(
    shop_id: int,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    # Получаем user_id из токена
    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    
    # Проверяем, что магазин существует и принадлежит пользователю
    store = await get_shop_by_id(session=session, shop_id=shop_id)
    if not store or store.user_id != user_id: 
        raise HTTPException(status_code=404, detail="Магазин не найден")
    

    task_status = await create_update_orders_statuses_task(session, user_id, store.id)
    return task_status
    
@router.post("/{shop_id}/start-orders-import")
async def start_orders_import(
    shop_id: int,
    data: dict,
    request: Request,
    session: AsyncSession = Depends(db_helper.session_getter)
):
    # Получаем user_id из токена
    payload = get_payload_from_token_from_headers(request=request)
    user_id = await get_id_user(session=session, login=payload['sub'])
    
    # Проверяем, что магазин существует и принадлежит пользователю
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    if not shop or shop.user_id != user_id: 
        raise HTTPException(status_code=404, detail="Магазин не найден")
    client_id_ozon = shop.client_id
    api_key_ozon = shop.api_key

    start_to = data['start_to']
    end_to = data['end_to']
    extra_options_value = data['extra_options_value']
    response_orders_ozon = await import_ozon_orders(client_id_ozon, api_key_ozon, start_to, end_to)
    # with open(f"response_orders_ozon.json", "w", encoding="utf-8") as f:
    #     json.dump(response_orders_ozon, f, ensure_ascii=False, indent=4)
    print(f"Заказы с озона {response_orders_ozon['result']['count']}")
    response_orders_ms = await main_orders_list_req(start_to, end_to)

    # список заказов из МойСклад
    ms_numbers = {order["name"] for order in response_orders_ms}

    # заказы из Ozon
    ozon_postings = response_orders_ozon["result"]["postings"]

    # фильтрация новых заказов
    new_orders = [
        posting
        for posting in ozon_postings
        if posting["posting_number"] not in ms_numbers
    ]
    print("Новых заказов:", len(new_orders))
    if len(new_orders) > 0:
        await create_import_orders_task(session, new_orders, user_id, shop.id)
    return {
        "quantity" : len(new_orders)
    }


from datetime import datetime, timedelta, timezone
import aiohttp

def build_ozon_dates(start_date: str, end_date: str):
    start_dt = datetime.strptime(start_date, "%Y-%m-%d").replace(
        tzinfo=timezone.utc
    )

    now = datetime.now(timezone.utc)
    end_dt = datetime.strptime(end_date, "%Y-%m-%d").replace(
        hour=23,
        minute=59,
        second=59,
        tzinfo=timezone.utc
    )

    if end_dt > now:
        end_dt = now

    return (
        start_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        end_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    )


async def import_ozon_orders(client_id_ozon, api_key_ozon, start_to, end_to):
    headers = {
        "Client-Id": client_id_ozon,
        "Api-Key": api_key_ozon,
        "Content-Type": "application/json"
    }

    url = "https://api-seller.ozon.ru/v4/posting/fbs/list"

    since, to = build_ozon_dates(start_to, end_to)

    limit = 100
    offset = 0
    all_postings = []

    async with aiohttp.ClientSession() as session:
        while True:
            payload = {
                "dir": "DESC",
                "filter": {
                    "since": since,
                    "to": to
                },
                "limit": limit,
                "offset": offset,
                "with": {
                    "analytics_data": True,
                    "barcodes": True,
                    "financial_data": True
                }
            }

            async with session.post(
                url,
                headers=headers,
                json=payload
            ) as response:

                resp_json = await response.json()

                if response.status != 200:
                    raise Exception(resp_json)

            postings = resp_json.get("postings", [])

            if not postings:
                break

            # Только новые необработанные
            # postings = [
            #     p for p in postings
            #     if p["status"] in [
            #         "awaiting_registration",
            #         "awaiting_packaging"
            #     ]
            # ]

            all_postings.extend(postings)

            if not resp_json.get("has_next", False):
                break

            offset += limit

    return {
            "result": {
                "count": len(all_postings),
                "postings": all_postings
            }
        }