import os
import json
from functions.get_all_stores import get_all_stores

def create_shop():
    existing_stores = get_all_stores()

    print("Введите название магазина:")
    name_store = input("Ввод: ").strip()

    if name_store in existing_stores:
        print("❌ Магазин с таким названием уже существует!")
        return

    print("Введите client-id магазина:")
    clientID_store = input("Ввод: ")

    print("Введите api-key магазина:")
    apiKey_store = input("Ввод: ")

    store_dir = f"stores/{name_store}"
    os.makedirs(store_dir, exist_ok=False)

    store_info = {
        "name_store": name_store,
        "clientID_store": clientID_store,
        "apiKey_store": apiKey_store,
    }

    with open(f"{store_dir}/info.json", "w", encoding="utf-8") as f:
        json.dump(store_info, f, ensure_ascii=False, indent=4)

    print("✅ Магазин создан!")