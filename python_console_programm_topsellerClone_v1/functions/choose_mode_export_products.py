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
import os
import sys

def choose_mode_export_products(shop_id):
    while True:
        print(f'Выберите действие в разделе "Экспорт цен"')
        print("1. Экспортировать")
        print("2. Настройки для экспорта")
        print("3. Настройки складов")
        print("4. Автоматические дельта-обновления остатков")
        print("6. Вернутся к меню действий для магазина")
        choice = input("Введите номер действия: ")
        if choice == "1":
            export_main(shop_id)
        elif choice == "2":
            settings_for_export(shop_id)
        elif choice == "3":
            settings_storage(shop_id)
        elif choice == "4":
            automatic_delta_updates_of_balances(shop_id)
        elif choice == "6":
            break

def export_main(shop_id):
    pass
def settings_for_export(shop_id):
    print("Это просто заглушка и информация о том как сейчас все работает")
    print("Выгружать как остаток --- Доступно (quantity) учитывает резерв и ожидания")
    print("Если товар не привязан --- Ставить ноль товарам в расчетах")
    print("Если у товара остаток ноль --- Пусть выгрузится нулевой остаток на Озон")
    print("ENTER — назад")
    raw = input("> ").strip()
    if raw == "":
        return

def settings_storage(shop_id):
    base_data = get_shop_info(shop_id)
    info_path = f"stores/{base_data['name_store']}/info.json"

    warehouse_list_moysclad = get_warehouse_list_moysclad(shop_id)
    if "storages_ms" in base_data:
        if not normalize(warehouse_list_moysclad) == normalize(base_data["storages_ms"]):
            base_data["storages_ms"] = warehouse_list_moysclad
    else:
        base_data["storages_ms"] = warehouse_list_moysclad

    
    warehouse_list_ozon = get_warehouse_list_ozon(shop_id)

    if "storages_ozon" in base_data:
        if not normalize(warehouse_list_ozon) == normalize(base_data["storages_ozon"]):
            base_data["storages_ozon"] = warehouse_list_ozon
    else:
        base_data["storages_ozon"] = warehouse_list_ozon

    if not "storages_conn" in base_data:
        base_data["storages_conn"] = []

    while True:
        clear()
        print_list("Склады Ozon:", warehouse_list_ozon)
        print("Введите номер склада Ozon для настройки")
        print("ENTER — сохранить и выйти")

        ozon_index = choose_index(len(warehouse_list_ozon), allow_empty=True)
        if ozon_index is None:
            break

        ozon_wh = base_data["storages_ozon"][ozon_index]

        # ищем связь для КОНКРЕТНОГО склада
        storage_conn = next(
            (
                item for item in base_data["storages_conn"]
                if item["ozon_storage_id"] == ozon_wh["warehouse_id"]
            ),
            None
        )

        # если это первый раз ДЛЯ ЭТОГО склада — создаём
        if storage_conn is None:
            storage_conn = {
                "ozon_storage_name": ozon_wh["name"],
                "ozon_storage_id": ozon_wh["warehouse_id"],
                "connections": []
            }
            base_data["storages_conn"].append(storage_conn)

        # настраиваем связи
        ms_conn_list = configure_moysclad_links(ozon_wh, storage_conn, base_data)
        storage_conn["connections"] = ms_conn_list

    with open(info_path, "w", encoding="utf-8") as f:
        json.dump(base_data, f, ensure_ascii=False, indent=4)

    print("Настройки складов сохранены ✅")


def automatic_delta_updates_of_balances(shop_id):
    print("Пока без понятия что с этим делать")
    print("ENTER — назад")
    raw = input("> ").strip()
    if raw == "":
        return


    
def get_ozon_headers(shop_id):
    shop = get_shop_info(shop_id)

    return {
        "Client-Id": shop["clientID_store"],
        "Api-Key": shop["apiKey_store"],
        "Content-Type": "application/json"
    }
def clear():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()

def print_list(title, items):
    print(title)
    for i, item in enumerate(items, 1):
        print(f"{i}. {item['name']}")
    print()

def choose_index(max_value, allow_empty=False):
    value = input("> ").strip()
    if allow_empty and value == "":
        return None
    if not value.isdigit():
        return None
    value = int(value)
    if 1 <= value <= max_value:
        return value - 1
    return None

def get_warehouse_list_ozon(shop_id):
    headers = get_ozon_headers(shop_id)
    payload = {
        "limit": 200,
    }
    warehouse_ozon_link_request = "https://api-seller.ozon.ru/v2/warehouse/list"
    response = requests.post(
        warehouse_ozon_link_request,
        headers=headers,
        json=payload,
        timeout=15
    )

    # 👉 ПРОВЕРКА СТАТУСА
    if response.status_code != 200:
        print(f"Ошибка запроса: {response.status_code}")
        print(response.text)
        return

    result = response.json()
    append_list = []
    for warehouse in result["warehouses"]:
        main_info_warehouse = {
            "warehouse_id": warehouse["warehouse_id"],
            "name": warehouse["name"]
        }
        append_list.append(main_info_warehouse)
    return append_list

def get_warehouse_list_moysclad(shop_id):
    data_store = get_shop_info(shop_id)
    credentials = settings.credentialsMS
    base64_credentials = base64.b64encode(credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Accept-Encoding": "gzip",
        "Accept": "application/json;charset=utf-8",
    }

    url = "https://api.moysklad.ru/api/remap/1.2/entity/store"

    print("Запрашиваем список складов из МойСклад...")

    response = requests.get(
        url,
        headers=headers,
        timeout=15
    )

    if response.status_code != 200:
        print(f"Ошибка запроса к МойСклад: {response.status_code}")
        print(response.text)
        return

    result = response.json()
    with open(f"stores/{data_store['name_store']}/ms_warehouse.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=4)
    append_list = []
    for warehouse in result.get("rows", []):
        append_list.append({
            "warehouse_id": warehouse["id"],
            "name": warehouse["name"],
            "code": warehouse.get("code"),
            "path": warehouse.get("pathName", "")
        })
    return append_list

def configure_moysclad_links(ozon_wh, data, base_data):
    if len(data["connections"]) != 0:
        ms_list_id = data["connections"].copy()
    else:
        ms_list_id = []

    while True:
        clear()
        print(f"Ozon склад: {ozon_wh['name']}\n")
        print("Связанные склады МойСклад отмечены [X]\n")

        for i, ms in enumerate(base_data["storages_ms"], 1):
            mark = "[X]" if ms["warehouse_id"] in ms_list_id else "[ ]"
            print(f"{i}. {mark} {ms['name']}")

        print("\nВведите номера через пробел — переключить связь")
        print("ENTER — назад")
        print(f"clear — удалить все связи с складом {ozon_wh['name']}")
        raw = input("> ").strip()
        if raw == "":
            break
        if raw == "clear":
            ms_list_id = []
            continue
        for part in raw.split():
            if not part.isdigit():
                continue
            idx = int(part) - 1
            if 0 <= idx < len(base_data["storages_ms"]):
                ms_id = base_data["storages_ms"][idx]["warehouse_id"]
                if ms_id in ms_list_id:
                    ms_list_id.remove(ms_id)
                else:
                    ms_list_id.append(ms_id)

    return ms_list_id

def normalize(data):
    return {
        (item["warehouse_id"], item["name"])
        for item in data
    }