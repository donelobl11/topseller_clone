from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from core.models.products_stocks_export_settings import ProductsExportStocksSettings
from core.models.products_prices_export_settings import ProductsExportPricesSettings
from core.models.products_connections_settings import ProductsConnectionsSettings
from core.models.connections_table import Connections
from sqlalchemy import update

async def get_products_stocks_export_settings_by_shop_id( 
    db: AsyncSession,
    store_id: int
) -> ProductsExportStocksSettings | None:
    result = await db.execute(
        select(ProductsExportStocksSettings)
        .where(ProductsExportStocksSettings.ozon_store_id == store_id)
    )
    return result.scalar_one_or_none()

async def update_products_stocks_export_settings_by_shop_id(
    db: AsyncSession,
    store_id: int,
    data: dict
) -> ProductsExportStocksSettings | None:
    
    # обновляем запись
    await db.execute(
        update(ProductsExportStocksSettings)
        .where(ProductsExportStocksSettings.ozon_store_id == store_id)
        .values(**data)
    )

    await db.commit()

    # возвращаем обновлённую запись
    result = await db.execute(
        select(ProductsExportStocksSettings)
        .where(ProductsExportStocksSettings.ozon_store_id == store_id)
    )
    return result.scalar_one_or_none()

async def get_products_prices_export_settings_by_shop_id(
    db: AsyncSession,
    store_id: int
) -> ProductsExportPricesSettings | None:
    result = await db.execute(
        select(ProductsExportPricesSettings)
        .where(ProductsExportPricesSettings.ozon_store_id == store_id)
    )
    return result.scalar_one_or_none()

async def update_products_prices_export_settings_by_shop_id(
    db: AsyncSession,
    store_id: int,
    data: dict
) -> ProductsExportPricesSettings | None:
    
    # обновляем запись
    await db.execute(
        update(ProductsExportPricesSettings)
        .where(ProductsExportPricesSettings.ozon_store_id == store_id)
        .values(**data)
    )

    await db.commit()

    # возвращаем обновлённую запись
    result = await db.execute(
        select(ProductsExportPricesSettings)
        .where(ProductsExportPricesSettings.ozon_store_id == store_id)
    )
    return result.scalar_one_or_none()

async def get_products_connections_settings_by_shop_id(
    db: AsyncSession,
    store_id: int
) -> ProductsConnectionsSettings | None:
    result = await db.execute(
        select(ProductsConnectionsSettings)
        .where(ProductsConnectionsSettings.ozon_store_id == store_id)
    )
    return result.scalar_one_or_none()

async def update_products_connections_settings_by_shop_id(
    db: AsyncSession,
    store_id: int,
    data: dict
) -> ProductsConnectionsSettings | None:
    
    # обновляем запись
    await db.execute(
        update(ProductsConnectionsSettings)
        .where(ProductsConnectionsSettings.ozon_store_id == store_id)
        .values(**data)
    )

    await db.commit()

    # возвращаем обновлённую запись
    result = await db.execute(
        select(ProductsConnectionsSettings)
        .where(ProductsConnectionsSettings.ozon_store_id == store_id)
    )
    return result.scalar_one_or_none()

async def update_products_connections_table_by_shop_id(
    db: AsyncSession,
    store_id: int,
    data: dict
) -> Connections | None:
    
    # обновляем запись
    await db.execute(
        update(Connections)
        .where(Connections.ozon_store_id == store_id)
        .values(**data)
    )

    await db.commit()

    # возвращаем обновлённую запись
    result = await db.execute(
        select(Connections)
        .where(Connections.ozon_store_id == store_id)
    )
    return result.scalar_one_or_none()


async def get_products_connections_table_by_shop_id(
    db: AsyncSession,
    store_id: int
) -> Connections | None:
    result = await db.execute(
        select(Connections)
        .where(Connections.ozon_store_id == store_id)
    )
    return result.scalar_one_or_none()
