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
from core.schemas.store import ShopOzonUpdate
import json
from pathlib import Path

router = APIRouter(tags=["ozon_api"])
from sqlalchemy.inspection import inspect
from pathlib import Path
from fastapi import HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
from datetime import datetime
def sa_to_dict(obj):
    return {
        c.key: getattr(obj, c.key)
        for c in inspect(obj).mapper.column_attrs
    }

def default_serializer(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)

@router.get("/get-all-ozon-products")
async def get_all_ozon_products(
    session: AsyncSession = Depends(db_helper.session_getter)
):
    print("➡️ Старт эндпоинта /get-all-ozon-products")

    store = await get_shop_by_id(session, 2)
    print("Store получен:", store)

    if not store:
        print("❌ Store не найден")
        raise HTTPException(404, "Store not found")

    headers = {
        "Client-Id": store.client_id,
        "Api-Key": store.api_key,
        "Content-Type": "application/json"
    }

    url = "https://api-seller.ozon.ru/v3/product/list"

    all_products = []
    limit = 1000
    last_id = ""

    async with httpx.AsyncClient(timeout=60.0) as client:
        while True:
            print(f"➡️ Запрос к Ozon: last_id={last_id}, limit={limit}")
            payload = {
                "filter": {"visibility": "ALL"},
                "limit": limit,
                "last_id": last_id
            }

            response = await client.post(url, headers=headers, json=payload)
            print("Статус ответа Ozon:", response.status_code)

            if response.status_code != 200:
                print("❌ Ошибка от Ozon:", response.text)
                raise HTTPException(
                    status_code=response.status_code,
                    detail=response.text
                )

            data = response.json()
            items = data.get("result", {}).get("items", [])
            last_id = data.get("result", {}).get("last_id", "")

            print(f"➡️ Получено товаров в этом запросе: {len(items)}, last_id={last_id}")

            if not items:
                print("❌ Получено 0 товаров, выходим")
                break

            all_products.extend(items)

            # Если last_id пустой → конец
            if not last_id:
                print("➡️ Все товары получены")
                break

    # Сохраняем в JSON с безопасной сериализацией
    file_path = Path("ozon_products.json")
    with file_path.open("w", encoding="utf-8") as f:
        json.dump({"items": all_products}, f, ensure_ascii=False, indent=2, default=default_serializer)

    print("✅ Все товары сохранены в:", file_path)
    print("Всего товаров:", len(all_products))

    return {
        "status": "ok",
        "total_items": len(all_products),
        "file": str(file_path)
    }
import httpx
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

@router.get("/get-all-moysklad-products")
async def get_all_products_moysklad(
    session: AsyncSession = Depends(db_helper.session_getter)
):
    credentials = "admin@donelobl:Derov3KS5!vnre8i3nm"
    credentials_bytes = credentials.encode("utf-8")
    base64_credentials = base64.b64encode(credentials_bytes).decode("utf-8")
    url = "https://api.moysklad.ru/api/remap/1.2/entity/assortment"

    headers = {
        "Authorization": f"Basic {base64_credentials}",  # <-- credentials в base64
        "Accept-Encoding": "gzip",
        "Accept": "application/json;charset=utf-8",
    }

    all_items = []
    limit = 1000
    offset = 0

    async with httpx.AsyncClient(timeout=60.0) as client:
        while True:
            params = {"limit": limit, "offset": offset}
            response = await client.get(url, headers=headers, params=params)

            if response.status_code != 200:
                return {
                    "status_code": response.status_code,
                    "response_text": response.text
                }

            data = response.json()
            items = data.get("rows", [])
            all_items.extend(items)

            # если вернулось меньше limit → значит больше товаров нет
            if len(items) < limit:
                break

            offset += limit  # переходим к следующей странице

    # сохраняем в JSON
    file_path = Path("moysklad_products.json")
    with file_path.open("w", encoding="utf-8") as f:
        json.dump({"items": all_items}, f, ensure_ascii=False, indent=2)

    return {
        "status": "ok",
        "total_items": len(all_items),
        "file": str(file_path)
    }
