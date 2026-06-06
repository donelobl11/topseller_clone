from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models.orders_settings import OrdersSettings
from models.orders_import_settings import OrdersImportSettings
import base64
import asyncio
import aiohttp
import json

MS_URL = "https://api.moysklad.ru/api/remap/1.2"

async def get_all_sales_channels(headers):
    url = "https://api.moysklad.ru/api/remap/1.2/entity/saleschannel"
    
    limit = 1000
    offset = 0
    all_rows = []
    
    async with aiohttp.ClientSession() as session:
        while True:
            params = {
                "limit": limit,
                "offset": offset
            }
            
            async with session.get(url, headers=headers, params=params) as response:
                if response.status != 200:
                    # print(f"Ошибка при получении каналов продаж: {response.status}")
                    # print(await response.text())
                    return None
                
                data = await response.json()
                rows = data.get("rows", [])
                all_rows.extend(rows)
                
                # Проверяем, есть ли еще данные для загрузки
                if len(rows) < limit:
                    break
                    
                offset += limit
        
        return all_rows
    
async def get_all_projects(headers):
    url = "https://api.moysklad.ru/api/remap/1.2/entity/project"
    
    limit = 1000
    offset = 0
    all_rows = []
    
    async with aiohttp.ClientSession() as session:
        while True:
            params = {
                "limit": limit,
                "offset": offset
            }
            
            async with session.get(url, headers=headers, params=params) as response:
                if response.status != 200:
                    # print(f"Ошибка при получении проектов: {response.status}")
                    # print(await response.text())
                    return None
                
                data = await response.json()
                rows = data.get("rows", [])
                all_rows.extend(rows)
                
                # Проверяем, есть ли еще данные для загрузки
                if len(rows) < limit:
                    break
                    
                offset += limit
        return all_rows
    
async def get_orders_settings_by_shop_id(db, shop_id):
    result = await db.execute(
        select(OrdersSettings)
        .where(OrdersSettings.ozon_store_id == shop_id)
    )
    return result.scalar_one_or_none()

def get_headers_ms():
    credentials = "admin@donelobl:Derov3KS5!vnre8i3nm"
    base64_credentials = base64.b64encode(credentials.encode()).decode()

    return {
        "Authorization": f"Basic {base64_credentials}",
        "Accept": "application/json;charset=utf-8",
    }

async def get_all_counterparties(headers, search_text, limit = 5):
    
    """
    Контекстный поиск контрагентов через search с ограничением limit.
    Возвращает все найденные строки без фильтрации на точное совпадение.
    """

    API_URL_AGENTS = "https://api.moysklad.ru/api/remap/1.2/entity/counterparty"
    params = {"search": search_text, "limit": limit}

    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.get(API_URL_AGENTS, params=params, timeout=60) as resp:
            if resp.status != 200:
                text = await resp.text()
                raise RuntimeError(f"Ошибка API {resp.status}: {text}")
            data = await resp.json()
            return data.get("rows", [])
        
async def get_all_organizations(headers):
    url = "https://api.moysklad.ru/api/remap/1.2/entity/organization"
    limit = 1000
    offset = 0
    all_orgs = []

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
            
    return all_orgs

async def get_warehouse_list_moysclad(headers):
    url = "https://api.moysklad.ru/api/remap/1.2/entity/store"

    # print("Запрашиваем список складов из МойСклад...")
    all_wh = []
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers, timeout=15) as resp:
            if resp.status != 200:
                text = await resp.text()
                # print(f"Ошибка запроса к МойСклад: {resp.status}")
                return
            data = await resp.json()
            rows = data.get("rows", [])
            all_wh.extend(rows)

    return all_wh

async def import_orders(session, user_id, shop_id, other_info):

    headers = get_headers_ms()

    orders_settings = await get_orders_settings_by_shop_id(session, shop_id)

    organization_list = await get_all_organizations(headers)

    organization = None
    for org in organization_list:
        if org.get('name') == orders_settings.organization:
            organization = org
            break

    agent_list = await get_all_counterparties(headers, orders_settings.counterparty)

    if len(agent_list) > 1:
        raise

    agent = agent_list[0]

    warehouse_list = await get_warehouse_list_moysclad(headers)

    default_shipment_warehouse = None
    for warehouse in warehouse_list:
        if warehouse.get('name') == orders_settings.default_shipment_warehouse:
            default_shipment_warehouse = warehouse
            break

    projects_list = await get_all_projects(headers)

    project = None
    for pj in projects_list:
        if pj.get('name') == orders_settings.project:
            project = pj
            break

    salesChannel_list = await get_all_sales_channels(headers)

    salesChannel = None
    for sCh in salesChannel_list:
        if sCh.get('name') == orders_settings.sales_channel:
            salesChannel = sCh
            break

    semaphore = asyncio.Semaphore(10)

    async with aiohttp.ClientSession(headers=headers) as session_api:

        async def wrapper(order):
            async with semaphore:
                await create_order(
                    session_api,
                    order,
                    organization,
                    agent,
                    default_shipment_warehouse,
                    project,
                    salesChannel
                )

        tasks = [wrapper(order) for order in other_info]

        # print(f"[IMPORT] Запускаем {len(tasks)} задач")
        await asyncio.gather(*tasks)

async def get_product_meta(session, offer_id):


    url = f"{MS_URL}/entity/product"
    params = {"filter": f"code={offer_id}", "limit": 1}

    async with session.get(url, params=params) as resp:
        data = await resp.json()
    
    rows = data.get("rows", [])
    meta = rows[0]["meta"]
    return meta

from datetime import datetime
async def create_order(session, order, organization, agent,
                      default_shipment_warehouse, project, salesChannel):

    # print(f"[CREATE] Создание заказа {order['posting_number']}")

    positions = []
    descriptions = []

    for product in order["products"]:
        meta = await get_product_meta(session, product["offer_id"])
        positions.append({
            "name": product["name"],
            "quantity": float(product["quantity"]),
            "price": float(product["price"]["amount"]) * 100,
            "discount": 0,
            "vat": 0,
            "assortment": {
                "meta": meta
            },
        })
        
        description=""
        description+=f"{product['offer_id']} — артикул товара\n"
        description+=f"{str(product['price']['amount'])} — цена товара\n"
        description+=f"{str(product['name'])} — имя товара\n"
        description+=f"{str(product['quantity'])} — количество товара\n"
        if order['barcodes']:
            description+=f"{order['barcodes']['upper_barcode']} — верхний баркод наклейки\n" 
            description+=f"{order['barcodes']['lower_barcode']} — нижний баркод наклейки\n"
        descriptions.append(description)

    # print(f"[CREATE] Позиции собраны: {len(positions)}")

    moment = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # print(f"[CREATE] moment={moment}")
    attributes = []
    attributes.append({
        "meta": {
            "href": "https://api.moysklad.ru/api/remap/1.2/entity/customerorder/metadata/attributes/9bf280fa-ac9f-11ef-0a80-06da011ea751",
            "type": "attributemetadata",
            "mediaType": "application/json"
        },
        "id": "9bf280fa-ac9f-11ef-0a80-06da011ea751",
        "name": "Идентификатор склада",
        "type": "string",
        "value": str(order["analytics_data"]["warehouse_id"])
    })
    if order['barcodes']:
        attributes.append({
            "meta": {
                "href": "https://api.moysklad.ru/api/remap/1.2/entity/customerorder/metadata/attributes/98102e77-ac9f-11ef-0a80-02cd011d52d3",
                "type": "attributemetadata",
                "mediaType": "application/json"
            },
            "id": "98102e77-ac9f-11ef-0a80-02cd011d52d3",
            "name": "ШКВЕРХ",
            "type": "string",
            "value": order["barcodes"]["upper_barcode"]
        })
        attributes.append({
            "meta": {
                "href": "https://api.moysklad.ru/api/remap/1.2/entity/customerorder/metadata/attributes/993d618f-ac9f-11ef-0a80-0e350118349d",
                "type": "attributemetadata",
                "mediaType": "application/json"
            },
            "id": "993d618f-ac9f-11ef-0a80-0e350118349d",
            "name": "ШКНИЗ",
            "type": "string",
            "value": order["barcodes"]["lower_barcode"]
        })
    shipment_date = order['shipment_date_without_delay']
    deliveryPlannedMoment = datetime.fromisoformat(
        shipment_date.replace("Z", "")
    ).strftime("%Y-%m-%d %H:%M:%S.000")

    body = {
        "name": order["posting_number"],
        "moment": moment,
        "positions": positions,
        "deliveryPlannedMoment": deliveryPlannedMoment,
        "description": descriptions[0] if descriptions else "",
        "organization": {"meta": organization["meta"]},
        "agent": {"meta": agent["meta"]},
        "store": {"meta": default_shipment_warehouse["meta"]},
        "project": {"meta": project["meta"]},
        "salesChannel": {"meta": salesChannel["meta"]},
        "attributes": attributes,
    }

    # print("[CREATE] Отправляем запрос в МойСклад...")

    url = f"{MS_URL}/entity/customerorder"

    async with session.post(url, json=body) as resp:
        response_text = await resp.text()

        # print(f"[CREATE] Ответ API: {resp.status}")

        # if resp.status not in [200, 201]:
        #     print(f"[ERROR] Ошибка создания заказа {order['posting_number']}")
        #     print(response_text)
        # else:
        #     print(f"[SUCCESS] Создан заказ: {order['posting_number']}")