from functions.shop_info import get_shop_info
import json
import httpx
from pathlib import Path
import base64
from config import settings
from collections import Counter
async def create_connections_table(shop_id):
    data_store = get_shop_info(shop_id)

    all_products_ozon = await fetch_ozon_products(data_store)
    all_items_moysklad = await fetch_moysklad_products(data_store)
    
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
    x, y, z = link_products_by_code_and_offer_id(
        data_store,
        all_products_ozon,
        all_items_moysklad
    )

    print("🎉 Все данные получены и связаны")

async def fetch_ozon_products(data_store):
    print("➡️ Начинается получение всех товаров Ozon")

    headers = {
        "Client-Id": data_store["clientID_store"],
        "Api-Key": data_store["apiKey_store"],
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

    file_path = Path(f"stores/{data_store['name_store']}/ozon_products.json")
    with file_path.open("w", encoding="utf-8") as f:
        json.dump(
            {"items": all_products},
            f,
            ensure_ascii=False,
            indent=2
        )

    print(f"✅ Ozon товары сохранены: {len(all_products)}")

    return all_products



async def fetch_moysklad_products(data_store):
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

    file_path = Path(f"stores/{data_store['name_store']}/moysklad_products.json")
    with file_path.open("w", encoding="utf-8") as f:
        json.dump({"items": all_items}, f, ensure_ascii=False, indent=2)
    
    print("✅ МойСклад товары сохранены:", len(all_items))

    return all_items


def link_products_by_code_and_offer_id(
    data_store,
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

    connections = []
    not_linked_moysklad = []
    linked_offer_ids = set()

    # МойСклад → Ozon
    for item in all_items_moysklad:
        code = str(item.get("code"))

        if not code:
            continue

        ozon_product = ozon_by_offer_id.get(code)

        if ozon_product:
            linked_offer_ids.add(code)

            connections.append({
                "code": code,
                "moysklad_id": item.get("id"),
                "ozon_product_id": ozon_product.get("product_id"),
                "offer_id": ozon_product.get("offer_id"),
                "name": item.get("name")
            })
        else:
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

    # Сохранение
    base_path = Path(f"stores/{data_store['name_store']}")

    with (base_path / "connections.json").open("w", encoding="utf-8") as f:
        json.dump(
            {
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
            },
            f,
            ensure_ascii=False,
            indent=2
        )

    with (base_path / "not_linked_moysklad.json").open("w", encoding="utf-8") as f:
        json.dump(
            {"items": not_linked_moysklad},
            f,
            ensure_ascii=False,
            indent=2
        )

    with (base_path / "not_linked_ozon.json").open("w", encoding="utf-8") as f:
        json.dump(
            {"items": not_linked_ozon},
            f,
            ensure_ascii=False,
            indent=2
        )

    print("✅ Связывание завершено")
    print(f"🔗 Связано: {len(connections)}")
    print(f"❌ МойСклад без Ozon: {len(not_linked_moysklad)}")
    print(f"❌ Ozon без МойСклад: {len(not_linked_ozon)}")
    offer_id_counter = Counter(c["offer_id"] for c in connections)

    # оставляем только дубли
    duplicate_offer_ids = {
        offer_id: count
        for offer_id, count in offer_id_counter.items()
        if count > 1
    }

    print("🚨 Дубли offer_id (код → количество связей):")
    for offer_id, count in duplicate_offer_ids.items():
        print(f"  {offer_id} → {count}")
    return len(connections), len(not_linked_moysklad), len(not_linked_ozon)