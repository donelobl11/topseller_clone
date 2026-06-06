import asyncio
import logging
from logging.handlers import RotatingFileHandler

from sqlalchemy import select

from db_helper import db_helper
from models import ExportTask, TaskStatus, TaskType

import export_prices_task
from export_stoks_task import export_stocks
from import_orders_task import import_orders
from update_order_statuses import update_order_statuses


# =========================
# LOGGING
# =========================

logger = logging.getLogger("worker")

logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

# Логи в файл
file_handler = RotatingFileHandler(
    "worker.log",
    maxBytes=10 * 1024 * 1024,  # 10 MB
    backupCount=5,
    encoding="utf-8"
)

file_handler.setFormatter(formatter)

# Логи в консоль
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)


POLL_INTERVAL = 10


MANUAL_TASKS = [
    TaskType.EXPORTSTOCKS,
    TaskType.EXPORTPRICES,
    TaskType.IMPORTORDERS,
    TaskType.UPDATESTATUSESORDERS,
]

AUTO_TASKS = [
    TaskType.AUTOEXPORTSTOCKS,
    TaskType.AUTOUPDATESTATUSESORDERS,
]


async def get_pending_task(session):
    # Сначала ручные
    result = await session.execute(
        select(ExportTask)
        .where(
            ExportTask.status == TaskStatus.PENDING,
            ExportTask.type_task.in_(MANUAL_TASKS)
        )
        .order_by(ExportTask.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )

    task = result.scalar_one_or_none()

    if task:
        return task

    # Потом авто
    result = await session.execute(
        select(ExportTask)
        .where(
            ExportTask.status == TaskStatus.PENDING,
            ExportTask.type_task.in_(AUTO_TASKS)
        )
        .order_by(ExportTask.id)
        .limit(1)
        .with_for_update(skip_locked=True)
    )

    return result.scalar_one_or_none()


async def process_task(task, session):
    if task.type_task in (
        TaskType.EXPORTSTOCKS,
        TaskType.AUTOEXPORTSTOCKS
    ):
        await export_stocks(session, task.shop_id)

    elif task.type_task == TaskType.EXPORTPRICES:
        await export_prices_task.export_prices(
            session,
            task.shop_id
        )

    elif task.type_task == TaskType.IMPORTORDERS:
        await import_orders(
            session,
            task.user_id,
            task.shop_id,
            task.other_info
        )

    elif task.type_task in (
        TaskType.UPDATESTATUSESORDERS,
        TaskType.AUTOUPDATESTATUSESORDERS
    ):
        await update_order_statuses(
            session,
            task.user_id,
            task.shop_id,
            task.other_info
        )

    return {"message": "done"}


async def worker_loop():
    logger.info("WORKER запущен")

    while True:
        async with db_helper.session_factory() as session:
            task = await get_pending_task(session)

            if not task:
                await asyncio.sleep(POLL_INTERVAL)
                continue

            try:
                logger.info(
                    f"Взял задачу id={task.id} type={task.type_task}"
                )

                task.status = TaskStatus.PROCESSING
                await session.commit()

                result = await process_task(task, session)

                task.status = TaskStatus.DONE
                task.result = result

                logger.info(
                    f"Завершил задачу id={task.id}"
                )

            except Exception as e:
                logger.exception(
                    f"Ошибка в задаче id={task.id}: {e}"
                )

                task.status = TaskStatus.FAILED
                task.error = str(e)

            await session.commit()


if __name__ == "__main__":
    asyncio.run(worker_loop())