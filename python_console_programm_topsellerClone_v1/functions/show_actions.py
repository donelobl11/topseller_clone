import json
from functions.get_all_stores import get_all_stores
from functions.connections_table import create_connections_table
from functions.shop_info import get_shop_info
from functions.export_prices import choose_mode
from functions.choose_mode_export_products import choose_mode_export_products
import os
import asyncio

def show_actions(shop_id):
    while True:
        shop_info = get_shop_info(shop_id)
        shop_name = shop_info["name_store"]
        print(f"Выберите действие для {shop_name}")
        print("1. Изменить название, client-id и api-key.")
        print("2. Создать таблицу связей.")
        print("3. Получить информацию о магазине.")
        print("4. Экспорт цен.")
        print("5. Экспорт остатков.")
        print("6. Посмотреть таблицу связей.")
        print("7. Вернутся в главное меню.")
        choice = input("Введите номер действия: ")
        if choice == "1":
            change_main_info(shop_id)
        elif choice == "2":
            asyncio.run(create_connections_table(shop_id))
        elif choice == "3":
            print(shop_info)
            input("Чтобы вернутся к меню действий в магазине, нажмите Enter: ")
        elif choice == "4":
            choose_mode(shop_id)
        elif choice == "5":
            choose_mode_export_products(shop_id)
        elif choice == "6":
            return
        elif choice == "7":
            return


def change_main_info(shop_id):
    existing_stores = get_all_stores()
    shop_index = int(shop_id) - 1

    current_store_name = existing_stores[shop_index]
    current_store_dir = f"stores/{current_store_name}"
    info_path = f"{current_store_dir}/info.json"

    # Загружаем текущие данные
    with open(info_path, "r", encoding="utf-8") as f:
        store_info = json.load(f)

    print("Введите новое название магазина (Enter — оставить текущее, 1 — назад):")
    name_store = input("Ввод: ").strip()

    if name_store == "1":
        print("↩ Возврат в меню магазина")
        show_actions(shop_id)
        return

    if not name_store:
        name_store = store_info["name_store"]

    if name_store != current_store_name and name_store in existing_stores:
        print("❌ Магазин с таким названием уже существует!")
        change_main_info(shop_id)
        return

    print("Введите client-id магазина (Enter — оставить текущее):")
    clientID_store = input("Ввод: ").strip()
    if not clientID_store:
        clientID_store = store_info["clientID_store"]

    print("Введите api-key магазина (Enter — оставить текущее):")
    apiKey_store = input("Ввод: ").strip()
    if not apiKey_store:
        apiKey_store = store_info["apiKey_store"]

    # Если имя изменилось — переименовываем папку
    if name_store != current_store_name:
        new_store_dir = f"stores/{name_store}"
        os.rename(current_store_dir, new_store_dir)
        current_store_dir = new_store_dir

    # Обновляем данные
    store_info["name_store"] = name_store
    store_info["clientID_store"] = clientID_store
    store_info["apiKey_store"] = apiKey_store

    with open(f"{current_store_dir}/info.json", "w", encoding="utf-8") as f:
        json.dump(store_info, f, ensure_ascii=False, indent=4)

    print("✅ Данные магазина обновлены!")