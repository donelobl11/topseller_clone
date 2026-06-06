from sqlalchemy import String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.models.base import Base
from sqlalchemy.dialects.postgresql import JSONB 
from sqlalchemy import text
from sqlalchemy.ext.mutable import MutableDict

class ProductsExportStocksSettings(Base):
    __tablename__ = "products_export_stocks_settings"

    # связь 1:1 (уникальный FK)
    shop_ozon_id: Mapped[int] = mapped_column(
        ForeignKey("shopozons.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    shop_ozon = relationship("ShopOzon", back_populates="products_export_stocks_settings")



    unload_as_remainder: Mapped[str] = mapped_column(String, default="", nullable=False)
    if_the_product_is_not_linked: Mapped[str] = mapped_column(String, default="", nullable=False)
    if_the_product_has_zero_remaining_stock: Mapped[str] = mapped_column(String, default="", nullable=False)
    filter_remaining_stock_by_price: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    settings_warehouses: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB),server_default=text("'{}'::jsonb"),nullable=False)
    
    automatically_export_inventory_balances_for_products: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    automatic_delta_update_of_balances: Mapped[dict] = mapped_column(MutableDict.as_mutable(JSONB),server_default=text("'{}'::jsonb"),nullable=False)