from __future__ import annotations
from sqlalchemy import String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.models.base import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB  # если PostgreSQL
from enum import Enum


class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"

class ExportTask(Base):
    __tablename__ = "export_tasks"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    shop_id: Mapped[int]
    user_id: Mapped[int]
    status: Mapped[TaskStatus] = mapped_column(String, default=TaskStatus.PENDING)
    result: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)