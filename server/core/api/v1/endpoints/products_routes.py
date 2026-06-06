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
router = APIRouter(tags=["Products"])
from core.crud.products_export_stocks_settings import update_products_connections_table_by_shop_id, get_products_connections_table_by_shop_id

from core.crud.products_export_stocks_settings import get_products_stocks_export_settings_by_shop_id, get_products_prices_export_settings_by_shop_id, get_products_connections_settings_by_shop_id, update_products_stocks_export_settings_by_shop_id, update_products_prices_export_settings_by_shop_id, update_products_connections_settings_by_shop_id

@router.get("/{shop_id}/get-settings-export-stocks")
async def get_settings_export_stocks(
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
    settings_export_stocks = await get_products_stocks_export_settings_by_shop_id(session, shop_id)
    return settings_export_stocks

@router.put("/{shop_id}/update-settings-export-stocks")
async def change_export_stocks_settings(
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
    
    updated_settings = await update_products_stocks_export_settings_by_shop_id(
        db=session,
        shop_id=shop_id,
        data=data
    )

    if not updated_settings:
        raise HTTPException(status_code=404, detail="Настройки не найдены")

    return updated_settings
from core.requests.ms_requests import get_stocks_and_prices_map
@router.get("/{shop_id}/export-stocks")
async def export_stocks(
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


def normalize_name(name):
    return name.strip().lower()
def build_ozon_warehouse_map(ozon_warehouse_list):
    return {
        normalize_name(w["name"]): w["warehouse_id"]
        for w in ozon_warehouse_list
    }
def build_ozon_result(wh_connect, export_ost, ozon_warehouse_list):
    ozon_map = build_ozon_warehouse_map(ozon_warehouse_list)
    print(ozon_map)
    result = {}

    for ozon_wh, ms_warehouses in wh_connect.items():

        normalized_ozon = normalize_name(ozon_wh)

        warehouse_id = ozon_map.get(normalized_ozon)

        if warehouse_id is None:
            print(f"⚠️ Не найден warehouse_id для: {ozon_wh}")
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
                        print(f"❌ Ошибка {resp.status}: {text}")
                    else:
                        data = await resp.json()
                # маленькая пауза после каждого запроса
                await asyncio.sleep(1)  # задержка 1 секунда

        for batch in chunked(stocks, 100):
            tasks.append(asyncio.create_task(send_batch(batch)))

        await asyncio.gather(*tasks)

# import requests
from core.requests.ms_warehouse import get_warehouse_list_moysclad
from core.requests.ozon_warehouse import get_warehouse_list_ozon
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
    print("predexport")
    await export_to_ozon(sending_data, headers)
    with open("sending_data", "w", encoding="utf-8") as f:
        json.dump(sending_data, f, ensure_ascii=False, indent=4)
    return sending_data

import requests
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

    print("Делаем запрос в МойСклад...")
    async with aiohttp.ClientSession() as session:
        while url:
            async with session.get(url, headers=headers, params=params) as response:
                if response.status != 200:
                    print(f"Ошибка запроса к МойСклад: {response.status}")
                    print(await response.text())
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





@router.get("/{shop_id}/get-settings-export-prices")
async def get_settings_export_stocks(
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
    settings_export_stocks = await get_products_prices_export_settings_by_shop_id(session, shop_id)

    return settings_export_stocks

@router.put("/{shop_id}/update-settings-export-prices")
async def change_export_prices_settings(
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
    
    updated_settings = await update_products_prices_export_settings_by_shop_id(
        db=session,
        shop_id=shop_id,
        data=data
    )

    if not updated_settings:
        raise HTTPException(status_code=404, detail="Настройки не найдены")

    return updated_settings

@router.get("/{shop_id}/export-prices")
async def export_prices(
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
    connections = await get_products_connections_table_by_shop_id(session, shop_id)
    actual_connections = connections.connections.get("connections", [])
    connections_map = build_connections_map(actual_connections)
    headers_ozon = {
        "Client-Id": shop.client_id,
        "Api-Key": shop.api_key,
        "Content-Type": "application/json"
    }
    actual_items_MS = await get_actual_pricelist_MS()

    ozon_data = form_ozon_prices(
        items_ms=actual_items_MS,
        connections_map=connections_map,
        shop_name=shop.name,
        test_mode=False
    )
    if not ozon_data["prices"]:
        print("❌ Нет данных для отправки в OZON")
        return
    
    print(f"\n➡️ Подготовлено к отправке: {len(ozon_data['prices'])} товар(ов)")

    all_statuses = send_ozon_changes(
        headers=headers_ozon,
        data=ozon_data
    )

    return all_statuses


def build_connections_map(connections):
    return {
        c["moysklad_id"]: c
        for c in connections
    }

CREDENTIALS = "admin@donelobl:Derov3KS5!vnre8i3nm"

async def get_actual_pricelist_MS():
    print("➡️ Начинается получение всех товаров МойСклад")

    credentials = CREDENTIALS
    base64_credentials = base64.b64encode(credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Accept-Encoding": "gzip",
        "Accept": "application/json;charset=utf-8",
    }

    url = "https://api.moysklad.ru/api/remap/1.2/entity/assortment"

    all_items = []
    limit = 1000
    offset = 0

    async with httpx.AsyncClient(timeout=60.0) as client:
        while True:
            params = {"limit": limit, "offset": offset}
            response = await client.get(url, headers=headers, params=params)

            if response.status_code != 200:
                print("❌ MoySklad error:", response.text)
                return

            data = response.json()
            items = data.get("rows", [])
            all_items.extend(items)

            if len(items) < limit:
                break

            offset += limit

    return all_items

import base64
import json
import httpx
from pathlib import Path
import requests
import time
import asyncio
import math

def get_price_by_type(item, price_type_name):
    for price in item.get("salePrices", []):
        if price.get("priceType", {}).get("name") == price_type_name:
            return price.get("value")
    return None

def form_ozon_prices(items_ms, connections_map, shop_name, test_mode=False):
    ozon_payload = {"prices": []}
    if shop_name == "Козлов" or shop_name == "Покровская" or shop_name == "ИП Панфилова Александра Владимировна FBS":
        print(f"Магазин с особым ценовым режимом {shop_name}")

    for item in items_ms:
        ms_id = item.get("id")

        if ms_id not in connections_map:
            continue

        connection = connections_map[ms_id]

        price_value = get_price_by_type(item, "Цена Ozon Premium")

        if price_value is None:
            print(f"❌ Нет цены 'Цена Ozon Premium' для {item.get('name')}")
            continue

        # 🔥 ВОТ ОНО — исправление
        if shop_name == "Козлов" or shop_name == "Покровская" or shop_name == "ИП Панфилова Александра Владимировна FBS":
            print(f"Магазин с особым ценовым режимом {shop_name}")
            price_rub = math.ceil(price_value / 100 * 1.2)
        else:
            price_rub = math.ceil(price_value / 100)

        price_item = {
            "offer_id": str(connection["offer_id"]),
            "price": str(price_rub),   # ← уже рубли
            "min_price": "0",
            "old_price": "0"
        }

        ozon_payload["prices"].append(price_item)

        # 🧪 тестовый режим
        if test_mode:
            print("\n🧪 ТЕСТОВЫЙ ТОВАР")
            print("MS id:", ms_id)
            print("Название:", item.get("name"))
            print("offer_id:", connection["offer_id"])
            print("Цена (копейки):", price_value)
            print("Цена (₽, округление вверх):", price_rub)
            print("Payload для OZON:", price_item)
            break

    return ozon_payload



def send_ozon_changes(headers, data):
    change_price_url = 'https://api-seller.ozon.ru/v1/product/import/prices'
    prices = data['prices']

    chunk_size = 100
    all_statuses = []

    for i in range(0, len(prices), chunk_size):
        chunk = prices[i:i + chunk_size]
        payload = {'prices': chunk}

        req = requests.post(change_price_url, headers=headers, json=payload)

        try:
            res_json = req.json()
        except Exception:
            print(f"❌ Ошибка парсинга ответа OZON: {req.text}")
            raise

        if 'result' not in res_json:
            print(f"❌ Ошибка OZON: {res_json}")
            continue

        result_update_price = res_json['result']
        all_statuses.extend(result_update_price)

        for item in result_update_price:
            if not item.get('updated', True):
                print("❌ Не обновлено:", item['offer_id'], item.get('errors'))

        time.sleep(0.3)

    print(f"✅ OZON: обработано {len(all_statuses)} товаров")
    return all_statuses







@router.get("/{shop_id}/get-settings-connections")
async def get_settings_export_stocks(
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
    settings_export_stocks = await get_products_connections_settings_by_shop_id(session, shop_id)

    return settings_export_stocks

@router.put("/{shop_id}/update-settings-connections")
async def change_connections_settings(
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
    
    updated_settings = await update_products_connections_settings_by_shop_id(
        db=session,
        shop_id=shop_id,
        data=data
    )

    if not updated_settings:
        raise HTTPException(status_code=404, detail="Настройки не найдены")

    return updated_settings

@router.get("/{shop_id}/recreate-connections-table")
async def recreate_connections_table(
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
    
    all_products_ozon = await fetch_ozon_products(shop.client_id , shop.api_key )
    all_items_moysklad = await fetch_moysklad_products("admin@donelobl:Derov3KS5!vnre8i3nm")
    offer_ids = [
        str(item["offer_id"])
        for item in all_products_ozon
        if item.get("offer_id")
    ]
    counter = Counter(offer_ids)

    duplicates = {k: v for k, v in counter.items() if v > 1}
    print("Всего product_id:", len(all_products_ozon))
    print("Всего offer_id:", len(counter))
    print("offer_id с дублями:", len(duplicates))
    print("Пример дублей:", list(duplicates.items())[:5])
    connections, not_linked_ms, not_linked_ozon= link_products_by_code_and_offer_id(
        all_products_ozon,
        all_items_moysklad
    )
    await update_products_connections_table_by_shop_id(
        session,
        shop_id,
        {
            "connections":connections,
            "not_linked_ms":not_linked_ms,
            "not_linked_ozon":not_linked_ozon,
        }
    )
    result = await get_products_connections_table_by_shop_id(session, shop_id)
    return {result}

async def fetch_ozon_products(client_id, api_key):
    print("➡️ Начинается получение всех товаров Ozon")

    headers = {
        "Client-Id": client_id,
        "Api-Key": api_key,
        "Content-Type": "application/json"
    }

    url = "https://api-seller.ozon.ru/v3/product/list"
    limit = 1000

    all_products_map = {}  # product_id → product

    async with httpx.AsyncClient(timeout=60.0) as client:
        for visibility in ("ALL", "ARCHIVED"):
            print(f"➡️ Загрузка товаров с visibility={visibility}")
            last_id = ""

            while True:
                payload = {
                    "filter": {"visibility": visibility},
                    "limit": limit,
                    "last_id": last_id
                }

                response = await client.post(url, headers=headers, json=payload)

                if response.status_code != 200:
                    print("❌ Ozon error:", response.text)
                    break

                data = response.json()
                items = data.get("result", {}).get("items", [])
                last_id = data.get("result", {}).get("last_id", "")

                if not items:
                    break

                for item in items:
                    product_id = item.get("product_id")
                    if product_id:
                        all_products_map[product_id] = item

                if not last_id:
                    break

    all_products = list(all_products_map.values())

    return all_products

from typing import List, Dict, Any
import asyncio
from collections import Counter
async def fetch_moysklad_products(loginpass):
    print("➡️ Начинается получение всех товаров МойСклад (включая архивные)")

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

    print("✅ МойСклад номенклатура сохранена:", len(all_items))
    print(f"   - Товары: {len([i for i in all_items if i.get('meta', {}).get('type') == 'product'])}")
    print(f"   - Услуги: {len([i for i in all_items if i.get('meta', {}).get('type') == 'service'])}")
    print(f"   - Модификации: {len([i for i in all_items if i.get('meta', {}).get('type') == 'variant'])}")
    print(f"   - Комплекты: {len([i for i in all_items if i.get('meta', {}).get('type') == 'bundle'])}")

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
                print(f"❌ Ошибка при получении {entity_type}: {response.status_code} - {response.text}")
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
    
    print(f"   ✅ {entity_type}: получено {len(items)} записей (включая архивные)")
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

def link_products_by_code_and_offer_id(
    all_products_ozon,
    all_items_moysklad
):
    print("🔗 Начинается связывание товаров")

    # Индекс Ozon
    ozon_by_offer_id = {
        str(item["offer_id"]): item
        for item in all_products_ozon
        if item.get("offer_id")
    }

    # Индекс МойСклад по коду (список, т.к. возможны дубли)
    moysklad_by_code = {}
    for item in all_items_moysklad:
        code = str(item.get("code")) if item.get("code") else None
        if code:
            moysklad_by_code.setdefault(code, []).append(item)

    connections = []
    not_linked_moysklad = []
    linked_offer_ids = set()

    # МойСклад → Ozon
    for code, moysklad_items in moysklad_by_code.items():
        ozon_product = ozon_by_offer_id.get(code)

        if not ozon_product:
            # Нет Ozon товара с таким кодом
            for item in moysklad_items:
                not_linked_moysklad.append({
                    "code": code,
                    "moysklad_id": item.get("id"),
                    "name": item.get("name")
                })
            continue

        # Если в МойСклад несколько записей с одним кодом, выбираем лучшую по названию
        if len(moysklad_items) == 1:
            selected = moysklad_items[0]
        else:
            ozon_name = ozon_product.get("name", "")
            best_item = None
            best_score = -1.0
            for item in moysklad_items:
                score = similarity(ozon_name, item.get("name", ""))
                if score > best_score:
                    best_score = score
                    best_item = item
            selected = best_item

        if selected:
            connections.append({
                "code": code,
                "moysklad_id": selected.get("id"),
                "moysklad_meta": selected.get("meta"),
                "ozon_product_id": ozon_product.get("product_id"),
                "offer_id": ozon_product.get("offer_id"),
                "name": selected.get("name")
            })
            linked_offer_ids.add(code)

            # Остальные записи с тем же кодом (если были) добавляем в not_linked
            for item in moysklad_items:
                if item is not selected:
                    not_linked_moysklad.append({
                        "code": code,
                        "moysklad_id": item.get("id"),
                        "name": item.get("name")
                    })
        else:
            # На случай, если не нашлось (хотя по логике всегда должен быть хотя бы один)
            for item in moysklad_items:
                not_linked_moysklad.append({
                    "code": code,
                    "moysklad_id": item.get("id"),
                    "name": item.get("name")
                })

    # Ozon → МойСклад (обратная проверка)
    not_linked_ozon = []

    for offer_id, ozon_product in ozon_by_offer_id.items():
        if offer_id not in linked_offer_ids:
            not_linked_ozon.append({
                "offer_id": offer_id,
                "ozon_product_id": ozon_product.get("product_id")
            })

    linked_unique_ozon = {
        c["ozon_product_id"] for c in connections
    }

    print("Связанных уникальных Ozon:", len(linked_unique_ozon))
    print("✅ Связывание завершено")
    print(f"🔗 Связано: {len(connections)}")
    print(f"❌ МойСклад без Ozon: {len(not_linked_moysklad)}")
    print(f"❌ Ozon без МойСклад: {len(not_linked_ozon)}")
    
    # Проверка дублей offer_id
    offer_id_counter = Counter(c["offer_id"] for c in connections)
    duplicate_offer_ids = {
        offer_id: count
        for offer_id, count in offer_id_counter.items()
        if count > 1
    }

    if duplicate_offer_ids:
        print("🚨 Дубли offer_id (код → количество связей):")
        for offer_id, count in duplicate_offer_ids.items():
            print(f"  {offer_id} → {count}")
        print("🚨 Нужно исправить и пересоздать таблицу связей, иначе могут возникнуть ошибки.")
    else:
        print("✅ Дубли offer_id в связях отсутствуют.")
    
    return {
            "connections": connections,
            "stats": {
                "ozon_total": len(all_products_ozon),
                "moysklad_total": len(all_items_moysklad),

                "ozon_linked_unique": len(linked_unique_ozon),
                "ozon_not_linked": len(not_linked_ozon),

                "moysklad_linked": len({c["moysklad_id"] for c in connections}),
                "moysklad_not_linked": len(not_linked_moysklad),

                "total_connections": len(connections)
            }
    }, {"items": not_linked_moysklad}, {"items": not_linked_ozon}