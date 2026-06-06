from fastapi import FastAPI, Depends
from core.api import router as api_router
from core.middleware import logging_middleware, add_cors_middleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from contextlib import asynccontextmanager

from core.crud.products_export_stocks_settings import get_products_stocks_export_settings_by_shop_id

scheduler = AsyncIOScheduler()
import aiohttp
import asyncio
import base64
import json
import httpx
from pathlib import Path
import requests
import time
import asyncio
import math
from core.crud.products_export_stocks_settings import update_products_connections_table_by_shop_id, get_products_connections_table_by_shop_id

async def my_task():
    print("Начинаем автоматическое обновление остатков по всей бд.")
    shop_ids = await get_all_shops_id()
    session = db_helper.session_getter()
    for shop_id in shop_ids:
        shop = await session.execute(
            select(ShopOzon).where(ShopOzon.id == shop_id)
        )
        print(f"Начинаем обработку магазина с id {shop_id}, название магазина {shop.name}")
        result = await session.execute(
            select(User.credentials_base64)
            .join(ShopOzon, ShopOzon.user_id == User.id)
            .where(ShopOzon.id == shop_id)
        )
        base64_credentials = result.scalar_one_or_none()
        ms_stock_clean = req_moysclad_stock_all(base64_credentials)

        connections = await get_products_connections_table_by_shop_id(session, shop_id)
        valid_connections = []
        no_conn_stocks = []
        actual_connections = connections.connections.get("connections", [])

        for conn in actual_connections:
            moysklad_id = conn.get("moysklad_id")
            name = conn.get("name")

            found = False

            for product in ms_stock_clean:
                href = product.get("product_href_catalog", "")
                product_name = product.get("product_name", "")

                if moysklad_id in href or name in product_name:
                    conn["stores"] = product.get("stores", {})
                    valid_connections.append(conn)
                    found = True
                    break

            if not found:
                no_conn_stocks.append(conn)

        export_data = {"connections": valid_connections}
        export_stocks_settings = await get_products_stocks_export_settings_by_shop_id(session, shop_id)

        
        await send_stocks_ozon(shop, export_data, export_stocks_settings)

        print(f"Закончили обработку магазина с id {shop_id}, название магазина {shop.name}")

async def req_moysclad_stock_all(base64_credentials):

    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Accept": 'application/json;charset=utf-8',
    }

    url = "https://api.moysklad.ru/api/remap/1.2/report/stock/bystore"
    params = {"groupBy": "product", "limit": 1000, "offset": 0}

    all_rows = []

    while url:
        response = requests.get(url, headers=headers, params=params)
        if response.status_code != 200:
            return

        result = response.json()
        all_rows.extend(result.get("rows", []))

        # Если есть nextHref — переходим на следующую страницу
        url = result.get("meta", {}).get("nextHref")
        params = None  # При переходе по nextHref параметры уже включены в URL


    all_ms_products = await fetch_moysklad_products(base64_credentials)
    catalog = load_catalog_products(all_ms_products)
    clean_data = transform_stock(all_rows, catalog)

    return clean_data
def load_catalog_products(all_ms_products):
    data = all_ms_products

    catalog = {}

    for item in data:
        href = normalize_href(item.get("meta", {}).get("href"))
        name = item.get("name")

        if href:
            catalog[href] = {
                "name": name,
                "href": href
            }

    return catalog
def transform_stock(rows, catalog):
    result = []
    not_linked_stock = 0
    stock_hrefs = set()

    for row in rows:

        stock_href_raw = row.get("meta", {}).get("href")
        stock_href = normalize_href(stock_href_raw)

        if stock_href:
            stock_hrefs.add(stock_href)

        stores = {}
        for store in row.get("stockByStore", []):
            store_name = store.get("name")
            stock = store.get("stock", 0)
            stores[store_name] = stock

        catalog_item = catalog.get(stock_href)

        if catalog_item:
            catalog_name = catalog_item["name"]
            catalog_href = catalog_item["href"]
        else:
            catalog_name = None
            catalog_href = None
            not_linked_stock += 1

        result.append({
            "product_name": catalog_name,
            "product_href_stock": stock_href_raw,
            "product_href_catalog": catalog_href,
            "stores": stores
        })

    # ---- Проверяем каталог -> stock ----
    catalog_not_in_stock = []

    for href, item in catalog.items():
        if href not in stock_hrefs:
            catalog_not_in_stock.append(item)


    return result

def normalize_href(href):
    if not href:
        return None
    return href.split("?")[0]
from core.requests.ozon_warehouse import get_warehouse_list_ozon
async def send_stocks_ozon(shop, export_ost, export_stocks_settings):

    ozon_warehouse_list = await get_warehouse_list_ozon({
        "Client-Id": shop.client_id,
        "Api-Key": shop.api_key,
        "Content-Type": "application/json"
    })

    warehouse_connect_data = export_stocks_settings.settings_warehouses
    
    wh_connect = group_warehouses(warehouse_connect_data)
    sending_data = build_ozon_result(wh_connect, export_ost, ozon_warehouse_list)
    headers = {
        "Client-Id": shop.client_id,
        "Api-Key": shop.api_key,
        "Content-Type": "application/json"
    }

    await export_to_ozon(sending_data, headers)
    with open("sending_data", "w", encoding="utf-8") as f:
        json.dump(sending_data, f, ensure_ascii=False, indent=4)
    return sending_data

async def export_to_ozon(sending_data, headers):
    stocks = prepare_stocks_payload(sending_data)
    await send_stocks_to_ozon(stocks, headers)


async def send_stocks_to_ozon(stocks, headers):
    url = "https://api-seller.ozon.ru/v2/products/stocks"
    timeout = aiohttp.ClientTimeout(total=30)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        semaphore = asyncio.Semaphore(2)
        tasks = []

        async def send_batch(batch):
            async with semaphore:
                payload = {"stocks": batch}
                async with session.post(url, json=payload, headers=headers) as resp:
                    if resp.status != 200:
                        text = await resp.text()
                        print(f"❌ Ошибка {resp.status}: {text}")
                    else:
                        data = await resp.json()
                # маленькая пауза после каждого запроса
                await asyncio.sleep(1)  # задержка 1 секунда

        for batch in chunked(stocks, 100):
            tasks.append(asyncio.create_task(send_batch(batch)))

        await asyncio.gather(*tasks)

def chunked(data, size=100):
    for i in range(0, len(data), size):
        yield data[i:i + size]

def prepare_stocks_payload(sending_data):
    stocks = []

    for ozon_wh in sending_data.values():
        warehouse_id = ozon_wh["warehouse_id"]

        for product in ozon_wh["products"]:
            stock_value = int(product["stock"])
            
            stocks.append({
                "offer_id": product["offer_id"],
                "stock": max(0, stock_value),  # если отрицательное → 0
                "warehouse_id": warehouse_id
            })

    return stocks

def build_ozon_result(wh_connect, export_ost, ozon_warehouse_list):
    ozon_map = build_ozon_warehouse_map(ozon_warehouse_list)
    print(ozon_map)
    result = {}

    for ozon_wh, ms_warehouses in wh_connect.items():

        normalized_ozon = normalize_name(ozon_wh)

        warehouse_id = ozon_map.get(normalized_ozon)

        if warehouse_id is None:
            continue

        result[ozon_wh] = {
            "warehouse_id": warehouse_id,
            "products": []
        }

        for product in export_ost.get("connections", []):
            stores = product.get("stores", {})

            filtered_values = [
                int(stores.get(ms_wh, 0))  # если нет — берём 0
                for ms_wh in ms_warehouses
            ]

            max_stock = max(filtered_values) if filtered_values else 0

            result[ozon_wh]["products"].append({
                "offer_id": product.get("offer_id"),
                "product_id": product.get("ozon_product_id"),
                "name": product.get("name"),
                "stock": max(0, max_stock)
            })

    return result

def build_ozon_warehouse_map(ozon_warehouse_list):
    return {
        normalize_name(w["name"]): w["warehouse_id"]
        for w in ozon_warehouse_list
    }

def normalize_name(name):
    return name.strip().lower()

def group_warehouses(data):
    result = {}

    for record in data.values():
        ozon = record.get("ozon_wh")
        ms = record.get("ms_wh")

        if not ozon or not ms:
            continue

        if ozon not in result:
            result[ozon] = []

        result[ozon].append(ms)

    return result

from typing import List, Dict, Any
async def fetch_entity_type(
    client: httpx.AsyncClient, 
    url: str, 
    entity_type: str, 
    headers: Dict[str, str], 
    limit: int
):
    """
    Получает все элементы указанного типа (включая архивированные)
    """
    items = []
    offset = 0
    
    while True:
        # Фильтр для получения и активных, и архивированных элементов
        params = {
            "limit": limit,
            "offset": offset,
            "filter": "archived=true;archived=false"
        }
        
        try:
            response = await client.get(url, headers=headers, params=params)
            
            if response.status_code != 200:
                break
            
            data = response.json()
            rows = data.get("rows", [])
            
            if not rows:
                break
                
            items.extend(rows)
            
            # Если получили меньше, чем limit - значит это последняя страница
            if len(rows) < limit:
                break
                
            offset += limit
            
        except Exception as e:
            print(f"❌ Исключение при получении {entity_type}: {e}")
            break
    
    return items

async def fetch_moysklad_products(base64_credentials):

    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Accept-Encoding": "gzip",
        "Accept": "application/json;charset=utf-8",
    }

    # Определяем эндпоинты для разных типов номенклатуры
    endpoints = {
        "product": "https://api.moysklad.ru/api/remap/1.2/entity/product",
        "service": "https://api.moysklad.ru/api/remap/1.2/entity/service",
        "variant": "https://api.moysklad.ru/api/remap/1.2/entity/variant",
        "bundle": "https://api.moysklad.ru/api/remap/1.2/entity/bundle",
    }

    all_items = []
    limit = 1000

    async with httpx.AsyncClient(timeout=60.0) as client:
        # Параллельно выполняем запросы для всех типов номенклатуры
        tasks = []
        for entity_type, url in endpoints.items():
            tasks.append(fetch_entity_type(client, url, entity_type, headers, limit))
        
        results = await asyncio.gather(*tasks)
        
        # Объединяем все результаты
        for result in results:
            if result:
                all_items.extend(result)

    return all_items

from sqlalchemy.ext.asyncio import AsyncSession
from core.models import User
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from core.models import db_helper, ShopOzon
from core.models.orders_settings import OrdersSettings
from core.models.orders_import_settings import OrdersImportSettings

async def get_all_shops_id():
    # Создаю сессию с бд
    session = db_helper.session_getter()
    # Собираю id всех магазинов где нужно обновить остатки
    result = await session.scalars(
        select(ShopOzon.id)
        .join(ShopOzon.orders_import_settings)
        .where(
            ShopOzon.is_active == True,
            OrdersImportSettings.automatically_update_order_statuses == True
        )
    )

    shop_ids = result.all()
    return shop_ids



# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     scheduler.add_job(my_task, "interval", minutes=25)
#     scheduler.start()
    
#     yield
    
#     scheduler.shutdown()
# app = FastAPI(lifespan=lifespan)

app = FastAPI()

app.middleware("http")(logging_middleware)   
add_cors_middleware(app)
app.include_router(router=api_router, prefix='/api')

@app.get("/", tags=["BaseMethod"])
async def CheckConnection():
    return {"message": "User Management API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8003, reload=True)