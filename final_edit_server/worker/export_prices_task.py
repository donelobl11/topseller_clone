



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

CREDENTIALS = "admin@donelobl:Derov3KS5!vnre8i3nm"
import base64, httpx
async def get_actual_pricelist_MS():
    # print("➡️ Начинается получение всех товаров МойСклад")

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
                # print("❌ MoySklad error:", response.text)
                return

            data = response.json()
            items = data.get("rows", [])
            all_items.extend(items)

            if len(items) < limit:
                break

            offset += limit

    return all_items
import math
def get_price_by_type(item, price_type_name):
    for price in item.get("salePrices", []):
        if price.get("priceType", {}).get("name") == price_type_name:
            return price.get("value")
    return None

def form_ozon_prices(items_ms, connections_map, shop_name, test_mode=False):
    ozon_payload = {"prices": []}
    # if shop_name == "Козлов" or shop_name == "Покровская" or shop_name == "ИП Панфилова Александра Владимировна FBS":
        # print(f"Магазин с особым ценовым режимом {shop_name}")

    for item in items_ms:
        ms_id = item.get("id")

        if ms_id not in connections_map:
            continue

        connection = connections_map[ms_id]

        price_value = get_price_by_type(item, "Цена Ozon Premium")

        if price_value is None:
            # print(f"❌ Нет цены 'Цена Ozon Premium' для {item.get('name')}")
            continue

        # 🔥 ВОТ ОНО — исправление
        if shop_name == "Козлов" or shop_name == "Покровская" or shop_name == "ИП Панфилова Александра Владимировна FBS":
            # print(f"Магазин с особым ценовым режимом {shop_name}")
            price_rub = math.ceil(price_value / 100 * 1.1)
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
        # if test_mode:
        #     print("\n🧪 ТЕСТОВЫЙ ТОВАР")
        #     print("MS id:", ms_id)
        #     print("Название:", item.get("name"))
        #     print("offer_id:", connection["offer_id"])
        #     print("Цена (копейки):", price_value)
        #     print("Цена (₽, округление вверх):", price_rub)
        #     print("Payload для OZON:", price_item)
        #     break

    return ozon_payload

import json
async def export_prices(session, shop_id):
    

    
    # Проверяем, что магазин существует и принадлежит пользователю
    shop = await get_shop_by_id(session=session, shop_id=shop_id)
    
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
        # print("❌ Нет данных для отправки в OZON")
        return
    # with open("ozon_data.json", "w", encoding="utf-8") as f:
    #     json.dump(ozon_data, f, ensure_ascii=False, indent=4)
    # print(f"\n➡️ Подготовлено к отправке: {len(ozon_data['prices'])} товар(ов)")

    all_statuses = send_ozon_changes(
        headers=headers_ozon,
        data=ozon_data
    )

    return all_statuses

import time
import requests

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
            # print(f"❌ Ошибка парсинга ответа OZON: {req.text}")
            raise

        if 'result' not in res_json:
            # print(f"❌ Ошибка OZON: {res_json}")
            continue

        result_update_price = res_json['result']
        all_statuses.extend(result_update_price)

        # for item in result_update_price:
        #     if not item.get('updated', True):
                # print("❌ Не обновлено:", item['offer_id'], item.get('errors'))

        time.sleep(0.3)

    # print(f"✅ OZON: обработано {len(all_statuses)} товаров")
    return all_statuses

def build_connections_map(connections):
    return {
        c["moysklad_id"]: c
        for c in connections
    }