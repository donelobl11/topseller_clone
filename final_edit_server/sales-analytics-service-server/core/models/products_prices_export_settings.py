from __future__ import annotations
from sqlalchemy import String, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db import Base

class ProductsExportPricesSettings(Base):

    __tablename__ = "products_export_prices_settings"
    id: Mapped[int] = mapped_column(primary_key=True)
    ozon_store_id: Mapped[int] = mapped_column(
        ForeignKey("ozon_stores.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    store_ozon: Mapped["OzonStore"] = relationship(
        "OzonStore", 
        back_populates="products_export_prices_settings"
    )

    price_including_discounts: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    change_price_price_including_discounts: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    price_before_discounts: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    change_price_price_before_discounts: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    minimum_price: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    change_price_minimum_price: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    consider_the_minimum_price_when_adding_to_promotions: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)

    currency_of_prices: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    automatic_price_updates_for_products: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    automatic_price_including_discounts: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    automatic_change_price_price_including_discounts: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    automatic_price_before_discounts: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    automatic_change_price_price_before_discounts: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    automatic_minimum_price: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    automatic_change_price_minimum_price: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    automatic_consider_the_minimum_price_when_adding_to_promotions: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    
    __table_args__ = (
        Index("idx_export_prices_ozon_store_id", "ozon_store_id"),
        Index("idx_export_prices_automatic", "automatic_price_updates_for_products"),
    )