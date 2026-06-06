from functions.get_all_stores import get_all_stores
import json

def get_shop_info(shop_id):
    existing_stores = get_all_stores()
    
    shop_id = int(shop_id) - 1
    selected_store = existing_stores[shop_id]
    with open(f"stores/{selected_store}/info.json", "r", encoding="utf-8") as f:
        data_store = json.load(f)
    return data_store