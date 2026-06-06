import aiohttp
import asyncio
import base64
from typing import List, Dict, Any

def get_headers_ms():
    credentials = "admin@donelobl:Derov3KS5!vnre8i3nm"
    base64_credentials = base64.b64encode(credentials.encode()).decode()

    return {
        "Authorization": f"Basic {base64_credentials}",
        "Accept": "application/json;charset=utf-8",
    }

async def get_all_organizations():
    url = "https://api.moysklad.ru/api/remap/1.2/entity/organization"
    limit = 1000
    offset = 0
    all_orgs = []
    headers = get_headers_ms()

    async with aiohttp.ClientSession() as session:
        while True:
            params = {
                "limit": limit,
                "offset": offset
            }
            async with session.get(url, headers=headers, params=params) as resp:
                data = await resp.json()

            rows = data.get("rows", [])
            all_orgs.extend(rows)
            if len(rows) < limit:
                break

            offset += limit
            
    return {
        "count": len(all_orgs),
        "rows": all_orgs
    }


async def get_all_counterparties(search_text: str, limit: int = 5) -> List[Dict[str, Any]]:
    
    """
    Контекстный поиск контрагентов через search с ограничением limit.
    Возвращает все найденные строки без фильтрации на точное совпадение.
    """

    API_URL_AGENTS = "https://api.moysklad.ru/api/remap/1.2/entity/counterparty"
    headers = get_headers_ms()
    params = {"search": search_text, "limit": limit}

    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.get(API_URL_AGENTS, params=params, timeout=60) as resp:
            if resp.status != 200:
                text = await resp.text()
                raise RuntimeError(f"Ошибка API {resp.status}: {text}")
            data = await resp.json()
            return data.get("rows", [])

async def get_warehouse_list_moysclad():
    url = "https://api.moysklad.ru/api/remap/1.2/entity/store"
    headers = get_headers_ms()

    print("Запрашиваем список складов из МойСклад...")

    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers, timeout=15) as resp:
            if resp.status != 200:
                text = await resp.text()
                print(f"Ошибка запроса к МойСклад: {resp.status}")
                print(text)
                return
            data = await resp.json()

    return data

async def get_all_projects():
    url = "https://api.moysklad.ru/api/remap/1.2/entity/project"
    
    limit = 1000
    offset = 0
    all_rows = []
    
    headers = get_headers_ms()
    
    async with aiohttp.ClientSession() as session:
        while True:
            params = {
                "limit": limit,
                "offset": offset
            }
            
            async with session.get(url, headers=headers, params=params) as response:
                if response.status != 200:
                    print(f"Ошибка при получении проектов: {response.status}")
                    print(await response.text())
                    return None
                
                data = await response.json()
                rows = data.get("rows", [])
                all_rows.extend(rows)
                
                # Проверяем, есть ли еще данные для загрузки
                if len(rows) < limit:
                    break
                    
                offset += limit
        
        # Формируем результирующий объект
        result = {
            "meta": data.get("meta", {}),
            "context": data.get("context", {}),
            "rows": all_rows
        }
        

        return result
    
async def get_all_statuses() -> List[Dict[str, Any]]:
    """
    Получение всех статусов заказа покупателя.
    Возвращает список словарей с информацией о статусах.
    """
    url = "https://api.moysklad.ru/api/remap/1.2/entity/customerorder/metadata"
    headers = get_headers_ms()

    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.get(url, timeout=60) as resp:
            if resp.status != 200:
                text = await resp.text()
                raise RuntimeError(f"Ошибка API {resp.status}: {text}")
            
            data = await resp.json()
            
            # Возвращаем список статусов в читаемом формате
            result = []
            for item in data.get("states", []):
                result.append({
                    "href": item["meta"]["href"],
                    "name": item["name"],
                    "id": item.get("id"),
                    "stateType": item.get("stateType")
                })
            
            return result

async def get_all_sales_channels():
    url = "https://api.moysklad.ru/api/remap/1.2/entity/saleschannel"
    
    limit = 1000
    offset = 0
    all_rows = []
    
    headers = get_headers_ms()
    
    async with aiohttp.ClientSession() as session:
        while True:
            params = {
                "limit": limit,
                "offset": offset
            }
            
            async with session.get(url, headers=headers, params=params) as response:
                if response.status != 200:
                    print(f"Ошибка при получении каналов продаж: {response.status}")
                    print(await response.text())
                    return None
                
                data = await response.json()
                rows = data.get("rows", [])
                all_rows.extend(rows)
                
                # Проверяем, есть ли еще данные для загрузки
                if len(rows) < limit:
                    break
                    
                offset += limit
        
        # Формируем результирующий объект
        result = {
            "rows": all_rows
        }
        
        return result
    

from datetime import datetime, timedelta, timezone
import asyncio
import aiohttp
BASE_URL = "https://api.moysklad.ru/api/remap/1.2"
CONCURRENT_REQUESTS = 12
UTC = timezone.utc

async def main_orders_list_req(start_to: str, end_to: str):
    headers = get_headers_ms()
    semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)
    timeout = aiohttp.ClientTimeout(total=120)

    start_dt, end_dt = build_ms_dates(start_to, end_to)
    async with aiohttp.ClientSession(headers=headers, timeout=timeout) as session:
        orders = await get_orders(session, start_dt, end_dt)

        print("Заказы с МоегоСклада:", len(orders))

        tasks = [
            get_positions_for_order(session, order, semaphore)
            for order in orders
        ]

        results = await asyncio.gather(*tasks)
        return results

async def get_orders(session, start_dt: datetime, end_dt: datetime):
    url = f"{BASE_URL}/entity/customerorder"

    # формат даты в ISO без Z
    start_iso = start_dt.strftime("%Y-%m-%d %H:%M:%S")
    end_iso = end_dt.strftime("%Y-%m-%d %H:%M:%S")

    params = {
        "limit": 1000,
        "filter": f"moment>={start_iso};moment<={end_iso}"
    }
    data = await fetch_json(session, url, params)

    rows = data.get("rows", [])

    return rows

async def get_positions_for_order(session, order, semaphore):
    async with semaphore:
        positions_url = order["positions"]["meta"]["href"]
        data = await fetch_json(
            session,
            positions_url,
            params={"expand": "assortment"}
        )

        products = []

        for p in data.get("rows", []):
            assortment = p.get("assortment", {})
            products.append({
                "name": assortment.get("name"),
                "quantity": p.get("quantity"),
                "price": p.get("price", 0) / 100
            })

        topseller_id = None
        for attr in order.get("attributes", []):
            if attr["name"] == "TOPSELLERID":
                topseller_id = attr.get("value")

        return {
            "id": order["id"],
            "href": order["meta"]["href"],
            "name": order["name"],
            "moment": order["moment"],
            "topseller_id": topseller_id,
            "products": products
        }

async def fetch_json(session, url, params=None):
    async with session.get(url, params=params) as resp:
        if resp.status == 429:
            await asyncio.sleep(1)
            return await fetch_json(session, url, params)

        if resp.status != 200:
            text = await resp.text()
            raise Exception(f"Ошибка {resp.status}: {text}")

        return await resp.json()

def build_ms_dates(start_to: str, end_to: str):
    """Строим даты для MoySklad: start - на 4 часа раньше, end - включительно"""
    start_dt = datetime.strptime(start_to, "%Y-%m-%d").replace(tzinfo=UTC)
    start_dt -= timedelta(hours=24)

    end_date = datetime.strptime(end_to, "%Y-%m-%d").date()
    now = datetime.now(UTC)
    today = now.date()

    if end_date == today:
        end_dt = now
    else:
        # конец дня 23:59:59
        end_dt = datetime.strptime(end_to, "%Y-%m-%d").replace(
            hour=23, minute=59, second=59, tzinfo=UTC
        )

    return start_dt, end_dt


from core.services.requests.ms_client import MoySkladClient
async def get_stocks_and_prices_map(credentials: str):
    client = MoySkladClient(credentials)

    try:
        # товары
        products = await client.fetch_all(
            url="https://api.moysklad.ru/api/remap/1.2/entity/product",
        )

        # остатки
        stocks = await client.fetch_all(
            url="https://api.moysklad.ru/api/remap/1.2/report/stock/bystore",
        )

        stocks_by_id = {}

        for stock_item in stocks:
            # Извлекаем id из meta.href
            href = stock_item.get("meta", {}).get("href", "")
            product_id =  href.split("/")[-1].split("?")[0] if href else None
            if product_id:
                stocks_by_id[product_id] = stock_item.get("stockByStore", [])

        # Объединяем только те товары, которые есть в stocks
        combined = []
        for product in products:
            product_id = product.get("id")
            # Пропускаем товары, которых нет в отчёте по остаткам
            if product_id not in stocks_by_id:
                continue
            
            combined_item = {
                "id": product_id,
                "name": product.get("name"),
                "code": product.get("code"),
                "salePrices": product.get("salePrices", []),
                "stockByStore": stocks_by_id[product_id]
            }
            combined.append(combined_item)

        return combined

    finally:
        await client.close()