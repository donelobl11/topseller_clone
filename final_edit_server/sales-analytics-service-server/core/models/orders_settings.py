from __future__ import annotations
from sqlalchemy import String, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db import Base


class OrdersSettings(Base):
    __tablename__ = "orders_settings"
    id: Mapped[int] = mapped_column(primary_key=True)
    ozon_store_id: Mapped[int] = mapped_column(
        ForeignKey("ozon_stores.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    store_ozon: Mapped["OzonStore"] = relationship(
        "OzonStore", 
        back_populates="orders_settings"
    )
    # --- строки ---
    organization: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    organizationHref: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    counterparty: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    counterpartyHref: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    default_shipment_warehouse: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    default_shipment_warehouseHref: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    project: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    projectHref: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    sales_channel: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    sales_channelHref: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    purchase_and_sale_agreement: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    organization_account: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    counterparty_account: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    employee: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    employee_department: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    numbering_in_the_customer_order: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    numbering_in_documents: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    price_of_goods_in_the_customers_order: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    price_of_goods_in_the_purchase_order: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    # статусы ozon
    ozon_awaiting_assembly: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_awaiting_delivery: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_being_delivered: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_delivered: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_controversial: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_arbitration: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_customer_delivery_arbitrage: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_canceled: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_cancelled_in_progress: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_cancelled_or_compensated: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_return: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_returned: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_returned_for_resale_to_FBO: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_disposed_of: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_returned_after_cancellation_in_progress: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    ozon_partial_refund: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    plus_hours_to_the_shipment_date: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    assembly_time: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    what_to_do_with_kopecks: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)
    currency_of_orders_and_documents: Mapped[str] = mapped_column(String, server_default="", default="", nullable=False)

    # --- bool ---
    new_counterparty_new_buyer: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    reserve: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    VAT: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    take_VAT_marketplace: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    accounting_for_changes_in_order: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    serial_numbers: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    filter_orders_from_the_selection: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    self_purchases: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)