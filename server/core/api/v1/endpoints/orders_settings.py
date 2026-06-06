from fastapi import APIRouter, Depends, Response, Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from config import settings
from core.models import db_helper
from core.schemas.auth import LoginRequest
from core.schemas.store import ShopOzonUpdate
from core.crud.users import create_or_update_user, get_id_user
from core.crud.tokens_utils import create_access_token, get_payload_from_token_from_headers, create_refresh_token, store_refresh_token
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


from core.requests.ms_requests import get_all_organizations, get_all_counterparties, get_warehouse_list_moysclad, get_all_projects, get_all_sales_channels, get_all_statuses, main_orders_list_req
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


    shop = await get_shop_by_id(session, shop_id)

    client_id_ozon = shop.client_id
    api_key_ozon = shop.api_key

    start_to = data['start_to']
    end_to = data['end_to']
    extra_options_value = data['extra_options_value']
    response_orders_ozon = await import_ozon_orders(client_id_ozon, api_key_ozon, start_to, end_to)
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

    # if new_orders:
    #     print("Начинаем создание заказов в МойСклад...")
    #     await create_orders(new_orders, shop, session)
    # else:
    #     print("Новых заказов нет.")


from datetime import datetime, timedelta, timezone
import aiohttp
async def import_ozon_orders(client_id_ozon, api_key_ozon, start_to, end_to):
    headers = {
        "Client-Id": client_id_ozon,
        "Api-Key": api_key_ozon,
        "Content-Type": "application/json"
    }
    url = "https://api-seller.ozon.ru/v3/posting/fbs/unfulfilled/list"

    start_dt, end_dt = build_ozon_dates(start_to, end_to)

    earlier_str = start_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    now_str = end_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    limit = 100
    offset = 0
    all_postings = []

    async with aiohttp.ClientSession() as session:

        while True:
            data = {
                "dir": "ASC",
                "filter": {
                    "cutoff_from": earlier_str,
                    "cutoff_to": now_str,
                },
                "limit": limit,
                "offset": offset,
                "with": {
                    "analytics_data": True,
                    "barcodes": True,
                    "financial_data": True,
                    "legal_info": True,
                    "translit": True
                }
            }

            async with session.post(url, headers=headers, json=data) as response:
                resp_json = await response.json()

            postings = resp_json["result"]["postings"]
            count = resp_json["result"]["count"]

            all_postings.extend(postings)

            offset += limit

            if offset >= count:
                break

    return {
        "result": {
            "count": len(all_postings),
            "postings": all_postings
        }
    }

def build_ozon_dates(start_to: str, end_to: str):
    start_dt = datetime.strptime(start_to, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    
    now = datetime.now(timezone.utc)
    end_date = datetime.strptime(end_to, "%Y-%m-%d").date()
    today = now.date()

    if end_date == today:
        end_dt = now
    else:
        # конец дня (23:59:59)
        end_dt = datetime.strptime(end_to, "%Y-%m-%d").replace(
            hour=23, minute=59, second=59, tzinfo=timezone.utc
        )

    return start_dt, end_dt


from datetime import datetime, timedelta, timezone
import asyncio
import json
import aiohttp
import base64
from config import settings

from core.requests.ms_requests import get_headers_ms
async def create_orders(new_orders, shop_info, session):

    settings = await get_orders_settings_by_shop_id(session, shop_info.id)
    semaphore = asyncio.Semaphore(10)  # ограничение параллельных запросов
    cache = {}
    headers = get_headers_ms()
    async with aiohttp.ClientSession(headers=headers) as session:

        async def wrapper(order):
            async with semaphore:
                await create_order(session, order, cache, settings)

        tasks = [wrapper(order) for order in new_orders]
        await asyncio.gather(*tasks)

MS_URL = "https://api.moysklad.ru/api/remap/1.2"
# ------------------------- Создание одного заказа -------------------------
async def create_order(session, order, cache, settings):


    positions = []
#     with open(f'stores/{store_info["name_store"]}/connections.json', "r", encoding="utf-8") as f:
#         connections = json.load(f)
#     descriptions = []

#     for product in order["products"]:
#         meta = await get_product_meta(session, product["offer_id"], cache)
#         if not meta:
#             print("Товар не найден:", product["offer_id"])
#             continue
#         meta = None
#         for con in connections["connections"]:
#             if con["offer_id"] == product["offer_id"]:
#                 meta = con["moysklad_meta"]
#         if meta == None:
#             print("Товар не найден:", product["offer_id"])

#         positions.append({
#             "name": product["name"],
#             "quantity": float(product["quantity"]),
#             "price": float(product["price"])*100,
#             "discount": 0,
#             "vat": 0,
#             "assortment": {
#                 "meta": meta
#             },
#         })

#         description = ""
#         description+=f"{product["offer_id"]} — артикул товара\n"
#         description+=f"{str(product["price"])} — цена товара\n"
#         description+=f"{str(product["name"])} — имя товара\n"
#         description+=f"{str(product["quantity"])} — количество товара\n"
#         description+=f"{order["barcodes"]["upper_barcode"]} — верхний баркод наклейки\n" 
#         description+=f"{order["barcodes"]["lower_barcode"]} — нижний баркод наклейки\n"
#         descriptions.append(description)

#     if not positions:
#         return

#     moment = datetime.fromisoformat(order["shipment_date"].replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M:%S")

    

#     attributes = []
#     attributes.append({
#         "meta": {
#             "href": "https://api.moysklad.ru/api/remap/1.2/entity/customerorder/metadata/attributes/9bf280fa-ac9f-11ef-0a80-06da011ea751",
#             "type": "attributemetadata",
#             "mediaType": "application/json"
#         },
#         "id": "9bf280fa-ac9f-11ef-0a80-06da011ea751",
#         "name": "Идентификатор склада",
#         "type": "string",
#         "value": str(order["analytics_data"]["warehouse_id"])
#     })
#     attributes.append({
#         "meta": {
#             "href": "https://api.moysklad.ru/api/remap/1.2/entity/customerorder/metadata/attributes/98102e77-ac9f-11ef-0a80-02cd011d52d3",
#             "type": "attributemetadata",
#             "mediaType": "application/json"
#         },
#         "id": "98102e77-ac9f-11ef-0a80-02cd011d52d3",
#         "name": "ШКВЕРХ",
#         "type": "string",
#         "value": order["barcodes"]["upper_barcode"]
#     })
#     attributes.append({
#         "meta": {
#             "href": "https://api.moysklad.ru/api/remap/1.2/entity/customerorder/metadata/attributes/993d618f-ac9f-11ef-0a80-0e350118349d",
#             "type": "attributemetadata",
#             "mediaType": "application/json"
#         },
#         "id": "993d618f-ac9f-11ef-0a80-0e350118349d",
#         "name": "ШКНИЗ",
#         "type": "string",
#         "value": order["barcodes"]["lower_barcode"]
#     })
    # body = {
    #     "name": order["posting_number"],
    #     "moment": moment,
    #     "positions": positions,
    #     "description": descriptions[0],
    #     # Добавляем обязательные поля
    #     "organization": {"meta": organization["meta"]},
    #     "agent": {"meta": agent["meta"]},
    #     "store": {"meta": default_warehouse["meta"]},
    #     "project": {"meta": store_info["project"]["meta"]},
    #     "salesChannel": {"meta": store_info["sales_channel"]["meta"]},
    #     "attributes": attributes,
    # }
#     url = f"{MS_URL}/entity/customerorder"

#     async with session.post(url, json=body) as resp:
#         if resp.status not in [200, 201]:
#             print("Ошибка создания заказа:", await resp.text())
#         else:
#             print("Создан заказ:", order["posting_number"])