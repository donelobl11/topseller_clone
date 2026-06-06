from __future__ import annotations
from sqlalchemy import String, ForeignKey, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db import Base
from enum import Enum

class LogisticModel(str, Enum):
    NONE = "none"
    FBO = "fbo"
    FBS = "fbs"
    RFBS = "rfbs"

class OzonStore(Base):
    __tablename__ = "ozon_stores"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), default="Новый магазин", server_default="Новый магазин", nullable=False)
    client_id: Mapped[str] = mapped_column(String(100), default="", server_default="", nullable=False)
    api_key: Mapped[str] = mapped_column(String(255), default="", server_default="", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false", nullable=False)
    logistic_model: Mapped[LogisticModel] = mapped_column(
        String(100), 
        default=LogisticModel.NONE, 
        server_default=LogisticModel.NONE.value,
        nullable=False
    )

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # ✅ Используем "User" в кавычках
    user: Mapped["User"] = relationship("User", back_populates="ozon_stores")

    # Остальные relationship
    orders_settings: Mapped["OrdersSettings"] = relationship(
        "OrdersSettings",
        back_populates="store_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    orders_import_settings: Mapped["OrdersImportSettings"] = relationship(
        "OrdersImportSettings",
        back_populates="store_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    products_export_stocks_settings: Mapped["ProductsExportStocksSettings"] = relationship(
        "ProductsExportStocksSettings",
        back_populates="store_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    products_export_prices_settings: Mapped["ProductsExportPricesSettings"] = relationship(
        "ProductsExportPricesSettings",
        back_populates="store_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    products_connections_settings: Mapped["ProductsConnectionsSettings"] = relationship(
        "ProductsConnectionsSettings",
        back_populates="store_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    connections: Mapped["Connections"] = relationship(
        "Connections",
        back_populates="store_ozon",
        uselist=False,
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_ozon_stores_user_id", "user_id"),
        Index("idx_ozon_stores_is_active", "is_active"),
    )