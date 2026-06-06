from sqlalchemy import String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.models.base import Base
from sqlalchemy.dialects.postgresql import JSONB 
from sqlalchemy import text
from sqlalchemy.ext.mutable import MutableDict

class Connections(Base):
    __tablename__ = "connections"

    # связь 1:1 (уникальный FK)
    shop_ozon_id: Mapped[int] = mapped_column(
        ForeignKey("shopozons.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )

    shop_ozon = relationship("ShopOzon", back_populates="connections")

    connections: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB),server_default=text("'{}'::jsonb"),nullable=False)
    not_linked_ms: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB),server_default=text("'{}'::jsonb"),nullable=False)
    not_linked_ozon: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB),server_default=text("'{}'::jsonb"),nullable=False)