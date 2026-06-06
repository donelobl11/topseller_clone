from __future__ import annotations
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from core.db import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import JSONB
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"

class TaskType(str, Enum):
    EXPORTSTOCKS = "export_stoks"
    AUTOEXPORTSTOCKS = "auto_export_stoks"
    EXPORTPRICES = "export_prices"
    IMPORTORDERS = "import_orders"
    UPDATESTATUSESORDERS = "update_statuses_orders"
    AUTOUPDATESTATUSESORDERS = "auto_update_statuses_orders"
    

class ExportTask(Base):
    __tablename__ = "export_tasks"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    shop_id: Mapped[int]
    user_id: Mapped[int]
    type_task: Mapped[TaskType] = mapped_column(
        String, 
        default=TaskType.EXPORTSTOCKS,
        server_default=TaskType.EXPORTSTOCKS.value,
        nullable=False
    )

    status: Mapped[TaskStatus] = mapped_column(
        String, 
        default=TaskStatus.PENDING,
        server_default=TaskStatus.PENDING.value,
        nullable=False
    )
    other_info: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    result: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)