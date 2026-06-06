from sqlalchemy import String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.models.base import Base


class OrdersImportSettings(Base):
    __tablename__ = "orders_import_settings"

    # связь 1:1 (уникальный FK)
    shop_ozon_id: Mapped[int] = mapped_column(
        ForeignKey("shopozons.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )

    shop_ozon = relationship("ShopOzon", back_populates="orders_import_settings")

    automatically_import_orders: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    automatically_update_order_statuses: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    change_the_order_shipment_date: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    change_order_contents_and_split_orders: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
