from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from core.models.orders_settings import OrdersSettings
from core.models.orders_import_settings import OrdersImportSettings
from sqlalchemy import update

async def get_orders_settings_by_shop_id(
    db: AsyncSession,
    shop_id: int
) -> OrdersSettings | None:
    result = await db.execute(
        select(OrdersSettings)
        .where(OrdersSettings.ozon_store_id == shop_id)
    )
    return result.scalar_one_or_none()

async def update_orders_settings_by_shop_id(
    db: AsyncSession,
    shop_id: int,
    data: dict
) -> OrdersSettings | None:
    
    # обновляем запись
    await db.execute(
        update(OrdersSettings)
        .where(OrdersSettings.ozon_store_id == shop_id)
        .values(**data)
    )

    await db.commit()

    # возвращаем обновлённую запись
    result = await db.execute(
        select(OrdersSettings)
        .where(OrdersSettings.ozon_store_id == shop_id)
    )
    return result.scalar_one_or_none()


async def get_orders_import_settings_by_shop_id(
    db: AsyncSession,
    shop_id: int
) -> OrdersImportSettings | None:
    result = await db.execute(
        select(OrdersImportSettings)
        .where(OrdersImportSettings.ozon_store_id == shop_id)
    )
    return result.scalar_one_or_none()

async def update_orders_import_settings_by_shop_id(
    db: AsyncSession,
    shop_id: int,
    data: dict
) -> OrdersImportSettings | None:

    # обновляем запись
    await db.execute(
        update(OrdersImportSettings)
        .where(OrdersImportSettings.ozon_store_id == shop_id)
        .values(**data)
    )

    await db.commit()

    # возвращаем обновлённую запись
    result = await db.execute(
        select(OrdersImportSettings)
        .where(OrdersImportSettings.ozon_store_id == shop_id)
    )
    return result.scalar_one_or_none()