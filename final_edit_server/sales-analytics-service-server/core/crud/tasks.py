from core.models import ExportTask, TaskStatus, TaskType
from sqlalchemy.exc import SQLAlchemyError
import traceback

async def create_export_stocks_task(session, user_id, store_id):
    try:
        new_task = ExportTask(
            shop_id=store_id,
            user_id=user_id,
            status=TaskStatus.PENDING,
            type_task=TaskType.EXPORTSTOCKS
        )
        session.add(new_task)
        await session.commit()
        await session.refresh(new_task)
        print("task created")
        return {"task_status": "Accepted"}

    except SQLAlchemyError:
        await session.rollback()
        traceback.print_exc()
        return None

async def create_auto_export_stocks_task(session, user_id, store_id):
    new_task = ExportTask(
        shop_id=store_id,
        user_id=user_id,
        status=TaskStatus.PENDING,
        type_task=TaskType.AUTOEXPORTSTOCKS
    )

    session.add(new_task)
    
async def create_export_prices_task(session, user_id, store_id):
    try:
        new_task = ExportTask(
            shop_id=store_id,
            user_id=user_id,
            status=TaskStatus.PENDING,
            type_task=TaskType.EXPORTPRICES
        )
        session.add(new_task)
        await session.commit()
        await session.refresh(new_task)
        print("task created")
        return {"task_status": "Accepted"}

    except SQLAlchemyError:
        await session.rollback()
        traceback.print_exc()
        return None


async def create_update_orders_statuses_task(session, user_id, store_id):
    try:
        new_task = ExportTask(
            shop_id=store_id,
            user_id=user_id,
            status=TaskStatus.PENDING,
            type_task=TaskType.UPDATESTATUSESORDERS
        )
        session.add(new_task)
        await session.commit()
        await session.refresh(new_task)
        print("task created")
        return {"task_status": "Accepted"}

    except SQLAlchemyError:
        await session.rollback()
        traceback.print_exc()
        return None
    
async def auto_create_update_orders_statuses_task(session, user_id, store_id):
    try:
        new_task = ExportTask(
            shop_id=store_id,
            user_id=user_id,
            status=TaskStatus.PENDING,
            type_task=TaskType.AUTOUPDATESTATUSESORDERS
        )
        session.add(new_task)
        await session.commit()
        await session.refresh(new_task)
        print("task created")
        return {"task_status": "Accepted"}

    except SQLAlchemyError:
        await session.rollback()
        traceback.print_exc()
        return None
    
async def create_import_orders_task(session, new_orders, user_id, store_id):
    try:
        new_task = ExportTask(
            shop_id=store_id,
            user_id=user_id,
            other_info=new_orders,
            status=TaskStatus.PENDING,
            type_task=TaskType.IMPORTORDERS
        )
        session.add(new_task)
        await session.commit()
        await session.refresh(new_task)
        print("task created")
        return {"task_status": "Accepted"}

    except SQLAlchemyError:
        await session.rollback()
        traceback.print_exc()
        return None