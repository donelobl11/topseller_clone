import os

def get_all_stores():
    stores_dir = "stores"

    if not os.path.exists(stores_dir):
        return []

    stores = []

    for name in os.listdir(stores_dir):
        path = os.path.join(stores_dir, name)
        if os.path.isdir(path):
            stores.append(name)

    return stores