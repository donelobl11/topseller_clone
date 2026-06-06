from sqlalchemy import Column, Integer, String, ForeignKey, Text, JSON, Enum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship, declarative_base
import enum
from .base import Base


class ShopOzon(Base):

    name: Mapped[str] = mapped_column(String(100), default='Новый магазин ozon', nullable=False)
    client_id: Mapped[str] = mapped_column(String(100), default='', nullable=False)
    api_key: Mapped[str] = mapped_column(String(100), default='', nullable=False)
    api_confirm: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    type_store: Mapped[str] = mapped_column(String(100), default='ozon', nullable=False)
    logistic_model: Mapped[str] = mapped_column(String(100), default='none', nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False) # Id владельца магазина
    user = relationship("User", back_populates="shopozons")


    orders_settings = relationship(
        "OrdersSettings",
        back_populates="shop_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    orders_import_settings = relationship(
        "OrdersImportSettings",
        back_populates="shop_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    products_export_stocks_settings = relationship(
        "ProductsExportStocksSettings",
        back_populates="shop_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    products_export_prices_settings = relationship(
        "ProductsExportPricesSettings",
        back_populates="shop_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    products_connections_settings = relationship(
        "ProductsConnectionsSettings",
        back_populates="shop_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    connections = relationship(
        "Connections",
        back_populates="shop_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )