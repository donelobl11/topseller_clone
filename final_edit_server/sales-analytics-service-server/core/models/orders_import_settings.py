from __future__ import annotations
from sqlalchemy import String, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db import Base


class OrdersImportSettings(Base):
    __tablename__ = "orders_import_settings"
    id: Mapped[int] = mapped_column(primary_key=True)
    ozon_store_id: Mapped[int] = mapped_column(
        ForeignKey("ozon_stores.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    store_ozon: Mapped["OzonStore"] = relationship(
        "OzonStore", 
        back_populates="orders_import_settings"
    )
    automatically_import_orders: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    automatically_update_order_statuses: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    change_the_order_shipment_date: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    change_order_contents_and_split_orders: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
