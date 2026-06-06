import httpx
import asyncio
import random


class MoySkladClient:
    def __init__(self, base64_credentials: str, timeout: float = 30.0):
        self.headers = {
            "Authorization": f"Basic {base64_credentials}",
            "Accept": "application/json;charset=utf-8",
            "Accept-Encoding": "gzip"
        }
        self.client = httpx.AsyncClient(timeout=timeout)

    async def close(self):
        await self.client.aclose()

    # --- базовый запрос с retry ---
    async def _request(self, url: str, params: dict | None = None, retries: int = 5):
        delay = 1

        for attempt in range(retries):
            try:
                response = await self.client.get(url, headers=self.headers, params=params)

                if response.status_code == 200:
                    return response.json()

                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", delay))
                    await asyncio.sleep(retry_after)
                    continue

                if response.status_code >= 500:
                    await asyncio.sleep(delay)
                    delay *= 2
                    continue

                raise Exception(f"HTTP {response.status_code}: {response.text}")

            except httpx.RequestError:
                await asyncio.sleep(delay + random.uniform(0, 0.5))
                delay *= 2

        raise Exception("Превышено количество попыток")

    # --- универсальная пагинация через offset ---
    async def fetch_all(
        self,
        url: str,
        limit: int = 1000,
        offset: int = 0,
        extra_params: dict | None = None,
    ):
        all_rows = []

        while True:
            params = {
                "limit": limit,
                "offset": offset,
                **(extra_params or {}),
            }

            data = await self._request(url, params=params)

            rows = data.get("rows", [])
            all_rows.extend(rows)

            if len(rows) < limit:
                break

            offset += limit

        return all_rows

    # --- вариант через nextHref ---
    async def fetch_all_next_href(
        self,
        url: str,
        params: dict | None = None,
    ):
        all_rows = []

        while url:
            data = await self._request(url, params=params)

            rows = data.get("rows", [])
            all_rows.extend(rows)

            url = data.get("meta", {}).get("nextHref")
            params = None

        return all_rows