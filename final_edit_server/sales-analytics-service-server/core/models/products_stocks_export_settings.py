from __future__ import annotations
from sqlalchemy import String, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db import Base
from sqlalchemy.dialects.postgresql import JSONB 
from sqlalchemy import text
from sqlalchemy.ext.mutable import MutableDict

class ProductsExportStocksSettings(Base):
    __tablename__ = "products_export_stocks_settings"
    id: Mapped[int] = mapped_column(primary_key=True)
    ozon_store_id: Mapped[int] = mapped_column(
        ForeignKey("ozon_stores.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    store_ozon: Mapped["OzonStore"] = relationship(
        "OzonStore", 
        back_populates="products_export_stocks_settings"
    )
    unload_as_remainder: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    if_the_product_is_not_linked: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    if_the_product_has_zero_remaining_stock: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    filter_remaining_stock_by_price: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)

    settings_warehouses: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), server_default=text("'{}'::jsonb"), nullable=False)
    
    automatically_export_inventory_balances_for_products: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    automatic_delta_update_of_balances: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB), server_default=text("'{}'::jsonb"),nullable=False)


    __table_args__ = (
        Index("idx_export_stocks_ozon_store_id", "ozon_store_id"),
        Index("idx_export_stocks_automatically", "automatically_export_inventory_balances_for_products"),
    )
