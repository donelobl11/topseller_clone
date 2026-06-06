import base64
import aiohttp
import asyncio


async def get_warehouse_list_moysclad(access):
    base64_credentials = base64.b64encode(access.encode()).decode()

    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Accept-Encoding": "gzip",
        "Accept": "application/json;charset=utf-8",
    }

    url = "https://api.moysklad.ru/api/remap/1.2/entity/store"

    print("Запрашиваем список складов из МойСклад...")

    timeout = aiohttp.ClientTimeout(total=15)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url, headers=headers) as response:

            if response.status != 200:
                print(f"Ошибка запроса к МойСклад: {response.status}")
                text = await response.text()
                print(text)
                return

            result = await response.json()

            append_list = []
            for warehouse in result.get("rows", []):
                append_list.append({
                    "warehouse_id": warehouse["id"],
                    "name": warehouse["name"],
                    "code": warehouse.get("code"),
                    "path": warehouse.get("pathName", ""),
                    "meta":  warehouse["meta"],
                })

            return append_list
        
async def get_warehouse_list_moysclad_with_base64_credentials(base64_credentials):

    headers = {
        "Authorization": f"Basic {base64_credentials}",
        "Accept-Encoding": "gzip",
        "Accept": "application/json;charset=utf-8",
    }

    url = "https://api.moysklad.ru/api/remap/1.2/entity/store"

    print("Запрашиваем список складов из МойСклад...")

    timeout = aiohttp.ClientTimeout(total=15)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url, headers=headers) as response:

            if response.status != 200:
                print(f"Ошибка запроса к МойСклад: {response.status}")
                text = await response.text()
                print(text)
                return

            result = await response.json()

            append_list = []
            for warehouse in result.get("rows", []):
                append_list.append({
                    "warehouse_id": warehouse["id"],
                    "name": warehouse["name"],
                    "code": warehouse.get("code"),
                    "path": warehouse.get("pathName", ""),
                    "meta":  warehouse["meta"],
                })

            return append_list