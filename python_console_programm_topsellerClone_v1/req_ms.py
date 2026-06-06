import aiohttp
import aiofiles
import asyncio
import json
from typing import Optional, Dict, Any

async def fetch_and_save_json_async(
    url: str,
    output_file: str,
    method: str = "GET",
    data: Optional[Dict] = None,
    headers: Optional[Dict] = None,
    params: Optional[Dict] = None,
    encoding: str = "utf-8"
) -> bool:
    """
    Асинхронно отправляет запрос и сохраняет результат в JSON файл.
    """
    try:
        async with aiohttp.ClientSession() as session:
            if method.upper() == "GET":
                async with session.get(url, headers=headers, params=params) as response:
                    response.raise_for_status()
                    result = await response.json()
            elif method.upper() == "POST":
                async with session.post(url, json=data, headers=headers, params=params) as response:
                    response.raise_for_status()
                    result = await response.json()
            else:
                raise ValueError(f"Unsupported method: {method}")
        
        # Асинхронно сохраняем в файл
        async with aiofiles.open(output_file, 'w', encoding=encoding) as f:
            await f.write(json.dumps(result, ensure_ascii=False, indent=4))
        
        print(f"✅ Successfully saved to {output_file}")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

# Использование
async def main():
    await fetch_and_save_json_async(
        url="https://api-seller.ozon.ru/v3/posting/fbs/get",
        output_file="response.json",
        method="POST",
        data={
        "posting_number": "39018817-0225-4",
        "with": {
            "analytics_data": False,
            "barcodes": False,
            "financial_data": False,
            "legal_info": False,
            "product_exemplars": False,
            "related_postings": True,
            "translit": False
            }
        },
        headers = {
            "Client-Id": "865425",
            "Api-Key": "4049210c-f382-4297-980f-f6190725b522"
        }

    )

asyncio.run(main())