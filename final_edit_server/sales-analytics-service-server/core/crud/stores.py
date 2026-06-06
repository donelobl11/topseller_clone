from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.exc import SQLAlchemyError
from core.models import OzonStore, OrdersSettings, OrdersImportSettings, ProductsExportStocksSettings, ProductsConnectionsSettings, Connections, ProductsExportPricesSettings
from core.models.ozon_store import LogisticModel
import traceback
from core.schemas.store import ShopOzonUpdate
from fastapi import HTTPException
# READ: получить все магазины пользователя
async def get_all_shops(session: AsyncSession, user_id: int) -> list[OzonStore]:
    try:
        result = await session.execute(
            select(OzonStore).where(OzonStore.user_id == user_id)
        )
        return result.scalars().all()
    except SQLAlchemyError:
        traceback.print_exc()
        return []
    

async def create_store( 
    session: AsyncSession,
    user_id: int,
    name: str = "Новый магазин ozon",
    client_id: str = "",
    api_key: str = "",
    logistic_model: LogisticModel = LogisticModel.NONE,
) -> OzonStore | None:
    try:
        new_shop = OzonStore(
            user_id=user_id,
            name=name,
            client_id=client_id,
            api_key=api_key,
            logistic_model=logistic_model,

            # 👇 ВОТ ЭТО КЛЮЧЕВОЕ
            orders_settings=OrdersSettings(),
            orders_import_settings=OrdersImportSettings(),
            products_export_stocks_settings=ProductsExportStocksSettings(),
            products_export_prices_settings=ProductsExportPricesSettings(),
            products_connections_settings=ProductsConnectionsSettings(),
            connections=Connections()
        )
        session.add(new_shop)
        await session.commit()
        await session.refresh(new_shop)

        return new_shop

    except SQLAlchemyError:
        await session.rollback()
        traceback.print_exc()
        return None
    


    

async def get_shop_by_id(session: AsyncSession, shop_id: int) -> OzonStore | None:
    try:
        result = await session.execute(
            select(OzonStore).where(OzonStore.id == shop_id)
        )
        return result.scalar_one_or_none()
    except SQLAlchemyError:
        traceback.print_exc()
        return None
    
async def update_shop_toogle(session: AsyncSession, shop_id: int, **kwargs) -> OzonStore | None:
    try:
        await session.execute(
            update(OzonStore)
            .where(OzonStore.id == shop_id)
            .values(**kwargs)
        )
        await session.commit()
        return await get_shop_by_id(session, shop_id)
    except SQLAlchemyError:
        await session.rollback()
        traceback.print_exc()
        return None
    
# UPDATE: обновить магазин
async def update_shop(
    session: AsyncSession,
    shop_id: int,
    user_id: int,
    data: ShopOzonUpdate
) -> OzonStore:
    result = await session.execute(
        select(OzonStore).where(
            OzonStore.id == shop_id,
            OzonStore.user_id == user_id
        )
    )

    shop = result.scalar_one_or_none()

    if not shop:
        raise HTTPException(status_code=404, detail="Магазин не найден")

    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(shop, field, value)

    await session.commit()
    await session.refresh(shop)

    return shop


# DELETE: удалить магазин
async def delete_shop(session: AsyncSession, shop_id: int) -> bool:
    """
    Удаляет магазин по shop_id.
    Возвращает True если успешно, False при ошибке.
    """
    try:
        await session.execute(
            delete(OzonStore).where(OzonStore.id == shop_id)
        )
        await session.commit()
        return True
    except SQLAlchemyError:
        await session.rollback()
        traceback.print_exc()
        return False