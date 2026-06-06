from functions.shop_info import get_shop_info
from config import settings
import base64
import json
import httpx
from pathlib import Path
import requests
import time
import asyncio
import math


async def export_prices_in_ozon(shop_id, test_mode=False):
    data_store = get_shop_info(shop_id)

    actual_items_MS = await get_actual_pricelist_MS()

    file_path = Path(f"stores/{data_store['name_store']}/moysklad_products.json")
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open("w", encoding="utf-8") as f:
        json.dump({"items": actual_items_MS}, f, ensure_ascii=False, indent=2)

    with open(
        f"stores/{data_store['name_store']}/connections.json",
        "r",
        encoding="utf-8"
    ) as f:
        connections_data = json.load(f)

    connections_map = build_connections_map(connections_data["connections"])

    ozon_data = form_ozon_prices(
        items_ms=actual_items_MS,
        connections_map=connections_map,
        settings=settings,
        test_mode=test_mode
    )

    if not ozon_data["prices"]:
        print("❌ Нет данных для отправки в OZON")
        return

    print(f"\n➡️ Подготовлено к отправке: {len(ozon_data['prices'])} товар(ов)")

    if test_mode:
        print("🧪 ТЕСТОВЫЙ РЕЖИМ — отправка в OZON ОТКЛЮЧЕНА")
        return

    send_ozon_changes(
        headers=get_ozon_headers(shop_id),
        data=ozon_data
    )
    
def choose_mode(shop_id):
    print("Выберите режим:")
    print("1 — боевой (все товары)")
    print("2 — тестовый (1 товар)")
    mode = input("Ввод: ").strip()
    if mode == "2":
        asyncio.run(export_prices_in_ozon(shop_id, test_mode=True))
    elif mode == "1":
        asyncio.run(export_prices_in_ozon(shop_id, test_mode=False))
    else:
        print("❌ Неверный режим")

async def get_actual_pricelist_MS():
    print("➡️ Начинается получение всех товаров МойСклад")

    credentials = settings.credentialsMS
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

def build_connections_map(connections):
    return {
        c["moysklad_id"]: c
        for c in connections
    }

def get_price_by_type(item, price_type_name):
    for price in item.get("salePrices", []):
        if price.get("priceType", {}).get("name") == price_type_name:
            return price.get("value")
    return None

def form_ozon_prices(items_ms, connections_map, settings, test_mode=False):
    ozon_payload = {"prices": []}

    for item in items_ms:
        ms_id = item.get("id")

        if ms_id not in connections_map:
            continue

        connection = connections_map[ms_id]
        price_value = get_price_by_type(item, settings.priceType)

        if price_value is None:
            print(f"❌ Нет цены '{settings.priceType}' для {item.get('name')}")
            continue

        # 🔥 ВОТ ОНО — исправление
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


def get_ozon_headers(shop_id):
    shop = get_shop_info(shop_id)

    return {
        "Client-Id": shop["clientID_store"],
        "Api-Key": shop["apiKey_store"],
        "Content-Type": "application/json"
    }