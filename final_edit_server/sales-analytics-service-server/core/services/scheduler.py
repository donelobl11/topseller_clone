import asyncio
from core.crud.tasks import create_auto_export_stocks_task, auto_create_update_orders_statuses_task
from core.crud.search_db import get_active_stores_with_auto_stock_export, get_active_stores_with_auto_update_orders_statuses
from core.services.db_session_maker import db_helper
import traceback
from sqlalchemy.exc import SQLAlchemyError



async def create_task_auto_export_stocks():
    async with db_helper.session_factory() as session:
        try:
            stores_list = await get_active_stores_with_auto_stock_export(session)

            if not stores_list:
                print("Нет магазинов для автоэкспорта")
                return

            for store in stores_list:
                await create_auto_export_stocks_task(
                    session=session,
                    user_id=store.user_id,
                    store_id=store.id
                )

            await session.commit()

            print(f"Создано задач: {len(stores_list)}")

        except SQLAlchemyError:
            await session.rollback()
            traceback.print_exc()

async def create_task_auto_update_orders_statuses():
    async with db_helper.session_factory() as session:
        try:
            stores_list = await get_active_stores_with_auto_update_orders_statuses(session)

            if not stores_list:
                print("Нет магазинов с автообновлением статуса")
                return

            for store in stores_list:
                await auto_create_update_orders_statuses_task(
                    session=session,
                    user_id=store.user_id,
                    store_id=store.id
                )

            await session.commit()

            print(f"Создано задач: {len(stores_list)}")

        except SQLAlchemyError:
            await session.rollback()
            traceback.print_exc()

async def task_auto_stocks_every_30_minutes():
    while True:
        try:
            await create_task_auto_export_stocks()
            await create_task_auto_update_orders_statuses()
        except Exception:
            traceback.print_exc()

        await asyncio.sleep(1800)
