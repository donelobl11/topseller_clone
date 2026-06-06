
from sqlalchemy import select, exists
from sqlalchemy.orm import selectinload

from core.models.ozon_store import OzonStore
from core.models.products_stocks_export_settings import ProductsExportStocksSettings
from core.models.orders_import_settings import OrdersImportSettings
from core.models.export_task import ExportTask, TaskType, TaskStatus
from sqlalchemy.ext.asyncio import AsyncSession

async def get_active_stores_with_auto_stock_export(session):
    stmt = (
        select(OzonStore)
        .join(
            ProductsExportStocksSettings,
            OzonStore.id == ProductsExportStocksSettings.ozon_store_id
        )
        .options(
            selectinload(OzonStore.products_export_stocks_settings)
        )
        .where(
            OzonStore.is_active.is_(True),
            ProductsExportStocksSettings.automatically_export_inventory_balances_for_products.is_(True),

            ~exists().where(
                ExportTask.shop_id == OzonStore.id,
                ExportTask.status == TaskStatus.PENDING,
                ExportTask.type_task == TaskType.AUTOEXPORTSTOCKS
            )
        )
    )

    result = await session.execute(stmt)
    return result.scalars().all()



async def get_active_stores_with_auto_update_orders_statuses(session):
    pending_task_exists = exists().where(
        ExportTask.shop_id == OzonStore.id,
        ExportTask.status == TaskStatus.PENDING,
        ExportTask.type_task == TaskType.AUTOUPDATESTATUSESORDERS
    )

    stmt = (
        select(OzonStore)
        .join(
            OrdersImportSettings,
            OzonStore.id == OrdersImportSettings.ozon_store_id
        )
        .options(
            selectinload(OzonStore.orders_import_settings)
        )
        .where(
            OzonStore.is_active.is_(True),
            OrdersImportSettings.automatically_update_order_statuses.is_(True),
            ~pending_task_exists
        )
    )

    result = await session.execute(stmt)
    return result.scalars().all()