from sqlalchemy import String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.models.base import Base
from sqlalchemy.dialects.postgresql import JSONB 
from sqlalchemy import text
from sqlalchemy.ext.mutable import MutableDict

class ProductsExportPricesSettings(Base):
    __tablename__ = "products_export_prices_settings"

    # связь 1:1 (уникальный FK)
    shop_ozon_id: Mapped[int] = mapped_column(
        ForeignKey("shopozons.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    shop_ozon = relationship("ShopOzon", back_populates="products_export_prices_settings")



    price_including_discounts: Mapped[str] = mapped_column(String, default="", nullable=False)
    change_price_price_including_discounts: Mapped[str] = mapped_column(String, default="", nullable=False)
    price_before_discounts: Mapped[str] = mapped_column(String, default="", nullable=False)
    change_price_price_before_discounts: Mapped[str] = mapped_column(String, default="", nullable=False)
    minimum_price: Mapped[str] = mapped_column(String, default="", nullable=False)
    change_price_minimum_price: Mapped[str] = mapped_column(String, default="", nullable=False)
    consider_the_minimum_price_when_adding_to_promotions: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    currency_of_prices: Mapped[str] = mapped_column(String, default="", nullable=False)

    automatic_price_updates_for_products: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    automatic_price_including_discounts: Mapped[str] = mapped_column(String, default="", nullable=False)
    automatic_change_price_price_including_discounts: Mapped[str] = mapped_column(String, default="", nullable=False)
    automatic_price_before_discounts: Mapped[str] = mapped_column(String, default="", nullable=False)
    automatic_change_price_price_before_discounts: Mapped[str] = mapped_column(String, default="", nullable=False)
    automatic_minimum_price: Mapped[str] = mapped_column(String, default="", nullable=False)
    automatic_change_price_minimum_price: Mapped[str] = mapped_column(String, default="", nullable=False)
    automatic_consider_the_minimum_price_when_adding_to_promotions: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
