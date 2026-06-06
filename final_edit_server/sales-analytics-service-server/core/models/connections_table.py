from __future__ import annotations
from sqlalchemy import String, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db import Base
from sqlalchemy.dialects.postgresql import JSONB 
from sqlalchemy import text
from sqlalchemy.ext.mutable import MutableDict

class Connections(Base):
    __tablename__ = "connections"
    id: Mapped[int] = mapped_column(primary_key=True)
    ozon_store_id: Mapped[int] = mapped_column(
        ForeignKey("ozon_stores.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    store_ozon: Mapped["OzonStore"] = relationship(
        "OzonStore", 
        back_populates="connections"
    )
    
    connections: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), server_default=text("'{}'::jsonb"),nullable=False)
    not_linked_ms: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), server_default=text("'{}'::jsonb"),nullable=False)
    not_linked_ozon: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), server_default=text("'{}'::jsonb"),nullable=False)