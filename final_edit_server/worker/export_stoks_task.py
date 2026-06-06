
from models import OzonStore, Connections, ProductsExportStocksSettings
from sqlalchemy import select, update, delete
from sqlalchemy.exc import SQLAlchemyError
import traceback

async def get_shop_by_id(session, shop_id) -> OzonStore | None:
    try:
        result = await session.execute(
            select(OzonStore).where(OzonStore.id == shop_id)
        )
        return result.scalar_one_or_none()
    except SQLAlchemyError:
        traceback.print_exc()
        return None
    
async def get_products_connections_table_by_shop_id(
    db, shop_id
) -> Connections | None:
    result = await db.execute(
        select(Connections)
        .where(Connections.ozon_store_id == shop_id)
    )
    return result.scalar_one_or_none()

async def get_products_stocks_export_settings_by_shop_id(
    db, shop_id
) -> ProductsExportStocksSettings | None:
    result = await db.execute(
        select(ProductsExportStocksSettings)
        .where(ProductsExportStocksSettings.ozon_store_id == shop_id)
    )
    return result.scalar_one_or_none()

async def export_stocks(
    session, shop_id
):

    # Проверяем, что магазин существует и принадлежит пользователю
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    ms_stock_clean = await req_moysclad_stock_all()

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

    sending_data = await send_stocks_ozon(shop, export_data, export_stocks_settings)
    return sending_data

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

import httpx
def normalize_name(name):
    return name.strip().lower()
def build_ozon_warehouse_map(ozon_warehouse_list):
    return {
        normalize_name(w["name"]): w["warehouse_id"]
        for w in ozon_warehouse_list
    }
def build_ozon_result(wh_connect, export_ost, ozon_warehouse_list):
    ozon_map = build_ozon_warehouse_map(ozon_warehouse_list)
    # print(ozon_map)
    result = {}

    for ozon_wh, ms_warehouses in wh_connect.items():

        normalized_ozon = normalize_name(ozon_wh)

        warehouse_id = ozon_map.get(normalized_ozon)

        if warehouse_id is None:
            # print(f"⚠️ Не найден warehouse_id для: {ozon_wh}")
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
def chunked(data, size=100):
    for i in range(0, len(data), size):
        yield data[i:i + size]

import aiohttp
import asyncio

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
                        # print(f"❌ Ошибка {resp.status}: {text}")
                    else:
                        data = await resp.json()
                # маленькая пауза после каждого запроса
                await asyncio.sleep(1)  # задержка 1 секунда

        for batch in chunked(stocks, 100):
            tasks.append(asyncio.create_task(send_batch(batch)))

        await asyncio.gather(*tasks)

# import requests
from requests_c.ms_warehouse import get_warehouse_list_moysclad
from requests_c.ozon_warehouse import get_warehouse_list_ozon
async def export_to_ozon(sending_data, headers):
    stocks = prepare_stocks_payload(sending_data)
    await send_stocks_to_ozon(stocks, headers)
import json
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
    # print("predexport")
    await export_to_ozon(sending_data, headers)
    
    return sending_data

import base64
async def req_moysclad_stock_all():
    credentials = 'admin@donelobl:Derov3KS5!vnre8i3nm'
    base64_credentials = base64.b64encode(credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Accept": 'application/json;charset=utf-8',
    }

    url = "https://api.moysklad.ru/api/remap/1.2/report/stock/bystore"
    params = {"groupBy": "product", "limit": 1000, "offset": 0}

    all_rows = []

    # print("Делаем запрос в МойСклад...")
    async with aiohttp.ClientSession() as session:
        while url:
            async with session.get(url, headers=headers, params=params) as response:
                if response.status != 200:
                    # print(f"Ошибка запроса к МойСклад: {response.status}")
                    # print(await response.text())
                    return

                result = await response.json()
                all_rows.extend(result.get("rows", []))

                # Переход на следующую страницу
                url = result.get("meta", {}).get("nextHref")
                params = None  # дальше params не нужны



    all_ms_products = await fetch_moysklad_products("admin@donelobl:Derov3KS5!vnre8i3nm")
    catalog = load_catalog_products(all_ms_products)
    clean_data = transform_stock(all_rows, catalog)

    return clean_data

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


from typing import List, Dict, Any
import asyncio
from collections import Counter
async def fetch_moysklad_products(loginpass):
    # print("➡️ Начинается получение всех товаров МойСклад (включая архивные)")

    credentials = loginpass
    base64_credentials = base64.b64encode(credentials.encode()).decode()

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

    # print("✅ МойСклад номенклатура сохранена:", len(all_items))
    # print(f"   - Товары: {len([i for i in all_items if i.get('meta', {}).get('type') == 'product'])}")
    # print(f"   - Услуги: {len([i for i in all_items if i.get('meta', {}).get('type') == 'service'])}")
    # print(f"   - Модификации: {len([i for i in all_items if i.get('meta', {}).get('type') == 'variant'])}")
    # print(f"   - Комплекты: {len([i for i in all_items if i.get('meta', {}).get('type') == 'bundle'])}")

    return all_items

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
                # print(f"❌ Ошибка при получении {entity_type}: {response.status_code} - {response.text}")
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
            # print(f"❌ Исключение при получении {entity_type}: {e}")
            break
    
    # print(f"   ✅ {entity_type}: получено {len(items)} записей (включая архивные)")
    return items


from difflib import SequenceMatcher

def similarity(a: str, b: str) -> float:
    """Return similarity ratio between two strings (case‑insensitive)."""
    if not a or not b:
        return 0.0
    a_norm = a.lower().strip()
    b_norm = b.lower().strip()
    if a_norm == b_norm:
        return 1.0
    return SequenceMatcher(None, a_norm, b_norm).ratio()