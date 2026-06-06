import json
from functions.get_all_stores import get_all_stores


def select_shop():
    existing_stores = get_all_stores()
    print("Список магазинов, выберите нужный:")
    for i, store in enumerate(existing_stores, start=1):
        print(f"{i}. {store}")

    num_select_shop = input("Ввод: ")
    return num_select_shop