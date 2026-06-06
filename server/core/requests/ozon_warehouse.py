import aiohttp
import asyncio


async def get_warehouse_list_ozon(headers):
    payload = {
        "limit": 200,
    }

    url = "https://api-seller.ozon.ru/v2/warehouse/list"

    timeout = aiohttp.ClientTimeout(total=15)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.post(url, headers=headers, json=payload) as response:

            # 👉 ПРОВЕРКА СТАТУСА
            if response.status != 200:
                print(f"Ошибка запроса: {response.status}")
                text = await response.text()
                print(text)
                return

            result = await response.json()

            append_list = []
            for warehouse in result.get("warehouses", []):
                append_list.append({
                    "warehouse_id": warehouse["warehouse_id"],
                    "name": warehouse["name"]
                })

            return append_list