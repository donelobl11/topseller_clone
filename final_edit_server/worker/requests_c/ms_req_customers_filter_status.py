import aiohttp
import json
import base64
import asyncio
from typing import List, Dict, Any, Optional

def get_headers_ms():
    credentials = 'admin@donelobl:Derov3KS5!vnre8i3nm'
    base64_credentials = base64.b64encode(credentials.encode()).decode()
    return {
        "Authorization": f"Basic {base64_credentials}",
        "Accept": 'application/json;charset=utf-8',
    }

async def get_all_statuses() -> List[Dict[str, Any]]:
    """
    Получение всех статусов заказа покупателя.
    Возвращает список словарей с информацией о статусах.
    """
    url = "https://api.moysklad.ru/api/remap/1.2/entity/customerorder/metadata"
    headers = get_headers_ms()  # твоя функция получения заголовков

    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.get(url, timeout=60) as resp:
            if resp.status != 200:
                text = await resp.text()
                raise RuntimeError(f"Ошибка API {resp.status}: {text}")
            
            data = await resp.json()
            
            # Возвращаем список статусов в читаемом формате
            result = []
            for item in data.get("states", []):
                result.append({
                    "href": item["meta"]["href"],
                    "name": item["name"],
                    "id": item.get("id"),
                    "stateType": item.get("stateType")
                })
            with open(f"all_states.json", "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=4)
            return result
        
# --- Функции для получения Meta-ссылок ---
async def get_entity_href(entity_type: str, entity_name: str) -> Optional[str]:
    """Универсальная функция для получения Meta-ссылки на любую сущность по её имени."""
    url = f"https://api.moysklad.ru/api/remap/1.2/entity/{entity_type}"
    headers = get_headers_ms()
    # Кодируем имя для фильтра, чтобы избежать проблем с пробелами и спецсимволами
    # aiohttp сделает это автоматически, но для надёжности можно экранировать вручную
    filter_str = f"name={entity_name}"
    params = {"filter": filter_str, "limit": 1}

    async with aiohttp.ClientSession(headers=headers) as session:
        async with session.get(url, params=params) as resp:
            if resp.status != 200:
                text = await resp.text()
                raise RuntimeError(f"Ошибка получения сущности '{entity_name}': {text}")
            data = await resp.json()
            rows = data.get("rows", [])
            if not rows:
                # Если сущность не найдена, возвращаем None, чтобы потом можно было это проверить
                return None
            # Возвращаем полную Meta-ссылку
            return rows[0]["meta"]["href"]

# --- Функции для работы с заказами ---
async def get_orders_by_status(
    status_name: str,
    organization_href: str,
    agent_href: str,
    project_href: Optional[str] = None,
    limit: int = 1000
):
    """Получить заказы по статусу, организации, контрагенту и опциональному проекту."""
    url = "https://api.moysklad.ru/api/remap/1.2/entity/customerorder"
    headers = get_headers_ms()
    all_orders = []
    offset = 0

    # Формируем базовый фильтр: статус, организация, контрагент
    filter_parts = [
        f"state.name={status_name}",
        f"organization={organization_href}",
        f"agent={agent_href}"
    ]
    # Если проект задан, добавляем его в фильтр
    if project_href:
        filter_parts.append(f"project={project_href}")

    base_filter = ";".join(filter_parts)

    async with aiohttp.ClientSession(headers=headers) as session:
        while True:
            # Формируем параметры запроса
            params = {
                "limit": limit,
                "offset": offset,
                "filter": base_filter,
                "order": "moment,desc"
            }
            async with session.get(url, params=params) as resp:
                if resp.status != 200:
                    text = await resp.text()
                    raise RuntimeError(f"Ошибка {resp.status} для статуса '{status_name}': {text}")
                data = await resp.json()
                rows = data.get("rows", [])
                if not rows:
                    break
                all_orders.extend(rows)
                offset += limit
                total = data.get("meta", {}).get("total", 0)
                if offset >= total:
                    break
    for item in all_orders:
        item["my_programm_status"] = status_name
    return all_orders

async def get_all_desired_orders(filter_ms):
    # 1. Получаем ссылки на все необходимые сущности
    org_href = await get_entity_href("organization", filter_ms["org_name"])
    agent_href = await get_entity_href("counterparty", filter_ms["agent_name"])
    # Получаем ссылку на проект, но не прерываем выполнение, если он не найден
    if filter_ms["project_name"]:
        project_href = await get_entity_href("project", filter_ms["project_name"])

    if not org_href or not agent_href:
        raise ValueError("Не удалось найти обязательные сущности: организацию или контрагента.")

    # 3. Собираем заказы для каждого статуса
    all_orders = []
    for status_name in filter_ms["filter_statuses"]:
        orders = await get_orders_by_status(status_name, org_href, agent_href, project_href)
        if len(orders) > 0:
            all_orders.extend(orders)

    return all_orders