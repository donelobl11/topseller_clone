from sqlalchemy import select
from models.orders_settings import OrdersSettings
import aiohttp
import asyncio
import json
from typing import Optional, Dict, Any
from requests_c.ms_req_customers_filter_status import get_all_desired_orders

from models import OzonStore
from sqlalchemy import select, update, delete
from sqlalchemy.exc import SQLAlchemyError
import traceback



async def update_order_statuses(session, user_id, shop_id, other_info):
    orders_settings = await get_orders_settings_by_shop_id(session, shop_id)
    status_map_user = {
        "Ожидает сборки" : orders_settings.ozon_awaiting_assembly,
        "Ожидает доставки" : orders_settings.ozon_awaiting_delivery,
        "Доставляется" : orders_settings.ozon_being_delivered,
        "Доставлен" : orders_settings.ozon_delivered,
        "Спорный" : orders_settings.ozon_controversial,
        "Арбитраж" : orders_settings.ozon_arbitration,
        "Клиентский арбитраж доставки" : orders_settings.ozon_customer_delivery_arbitrage,
        "Отменён" : orders_settings.ozon_canceled,
        "Отмена в процессе" : orders_settings.ozon_cancelled_in_progress,
        "Отмена / компенсация" : orders_settings.ozon_cancelled_or_compensated,
        "Возврат" : orders_settings.ozon_return,
        "Возвращен" : orders_settings.ozon_returned,
        "Возвращен для перепродажи на FBO" : orders_settings.ozon_returned_for_resale_to_FBO,
        "Утилизирован" : orders_settings.ozon_disposed_of,
        "Возврат после отмены в процессе" : orders_settings.ozon_returned_after_cancellation_in_progress,
        "Частичный возврат" : orders_settings.ozon_partial_refund
    }

    status_map_ozon = {
        "Ожидает сборки" : orders_settings.ozon_awaiting_assembly,
        "Ожидает доставки" : orders_settings.ozon_awaiting_delivery,
        "delivering" : "Доставляется",
        "delivered" : "Доставлен",
        "Спорный" : orders_settings.ozon_controversial,
        "Арбитраж" : orders_settings.ozon_arbitration,
        "Клиентский арбитраж доставки" : orders_settings.ozon_customer_delivery_arbitrage,
        "Отменён" : orders_settings.ozon_canceled,
        "Отмена в процессе" : orders_settings.ozon_cancelled_in_progress,
        "Отмена / компенсация" : orders_settings.ozon_cancelled_or_compensated,
        "Возврат" : orders_settings.ozon_return,
        "Возвращен" : orders_settings.ozon_returned,
        "Возвращен для перепродажи на FBO" : orders_settings.ozon_returned_for_resale_to_FBO,
        "Утилизирован" : orders_settings.ozon_disposed_of,
        "Возврат после отмены в процессе" : orders_settings.ozon_returned_after_cancellation_in_progress,
        "Частичный возврат" : orders_settings.ozon_partial_refund
    }

    filter_statuses = list({
        status_map_user["Ожидает сборки"],
        status_map_user["Ожидает доставки"],
        status_map_user["Доставляется"],
        status_map_user["Спорный"],
        status_map_user["Арбитраж"],
        status_map_user["Клиентский арбитраж доставки"]
    })

    filter_ms = {
        "org_name": orders_settings.organization,
        "agent_name": orders_settings.counterparty,
        "project_name": None if orders_settings.project == "" else orders_settings.project,
        "filter_statuses": filter_statuses
    }

    all_ms_orders_for_update = await get_all_desired_orders(filter_ms)
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    all_ozon_and_ms_orders_for_update = []
    
    for item in all_ms_orders_for_update:
        result = await fetch_and_save_json_async(
            url="https://api-seller.ozon.ru/v3/posting/fbs/get",
            method="POST",
            data={
            "posting_number": item["name"],
            "with": {
                "analytics_data": False,
                "barcodes": False,
                "financial_data": False,
                "legal_info": False,
                "product_exemplars": False,
                "related_postings": True,
                "translit": False
                }
            },
            headers = {
                "Client-Id": shop.client_id,
                "Api-Key": shop.api_key,
                "Content-Type": "application/json"
            }
        )
        all_ozon_and_ms_orders_for_update.append(
            {
                'ozon_result': {
                    "posting_number": result["result"]["posting_number"],
                    "status": result["result"]["status"],
                },
                'ms_result': {
                    "name": item["name"],
                    "status": item["my_programm_status"]
                }
            }
        )

    with open("all_desired_orders.json", "w", encoding="utf-8") as f:
        json.dump(all_ozon_and_ms_orders_for_update, f, ensure_ascii=False, indent=2)

async def get_orders_settings_by_shop_id(db, shop_id):
    result = await db.execute(
        select(OrdersSettings)
        .where(OrdersSettings.ozon_store_id == shop_id)
    )
    return result.scalar_one_or_none()

import base64
def get_headers_ms():
    credentials = 'admin@donelobl:Derov3KS5!vnre8i3nm'
    base64_credentials = base64.b64encode(credentials.encode()).decode()
    return {
        "Authorization": f"Basic {base64_credentials}",
        "Accept": 'application/json;charset=utf-8',
    }

async def get_shop_by_id(session, shop_id) -> OzonStore | None:
    try:
        result = await session.execute(
            select(OzonStore).where(OzonStore.id == shop_id)
        )
        return result.scalar_one_or_none()
    except SQLAlchemyError:
        traceback.print_exc()
        return None
    
async def fetch_and_save_json_async(
    url: str,
    method: str = "GET",
    data: Optional[Dict] = None,
    headers: Optional[Dict] = None,
    params: Optional[Dict] = None,
    encoding: str = "utf-8"
) -> bool:
    """
    Асинхронно отправляет запрос и сохраняет результат в JSON файл.
    """
    try:
        async with aiohttp.ClientSession() as session:
            if method.upper() == "GET":
                async with session.get(url, headers=headers, params=params) as response:
                    response.raise_for_status()
                    result = await response.json()
            elif method.upper() == "POST":
                async with session.post(url, json=data, headers=headers, params=params) as response:
                    response.raise_for_status()
                    result = await response.json()
            else:
                raise ValueError(f"Unsupported method: {method}")

        return result
        
    except Exception as e:
        return False