from __future__ import annotations
from sqlalchemy import String, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.db import Base

class ProductsConnectionsSettings(Base):

    __tablename__ = "products_connections_settings"
    id: Mapped[int] = mapped_column(primary_key=True)
    ozon_store_id: Mapped[int] = mapped_column(
        ForeignKey("ozon_stores.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    store_ozon: Mapped["OzonStore"] = relationship(
        "OzonStore", 
        back_populates="products_connections_settings"
    )

    get_product_data_from_ozon: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    link_recreate_only_specific_products: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    check_only_new_products: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)

    dont_want_to_use_product_links: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)

    settings_for_linking_products_ozon: Mapped[str] = mapped_column(String, server_default="Артикул", default="Артикул", nullable=False)
    settings_for_linking_products_ms: Mapped[str] = mapped_column(String, server_default="Код", default="Код", nullable=False)
    i_use_product_sets: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    i_use_packaging_in_products: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)
    add_archived_products_to_the_link_table: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)

    do_not_link_products: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)

    use_multiple_articles: Mapped[bool] = mapped_column(Boolean, server_default="false", default=False, nullable=False)


    __table_args__ = (
        Index("idx_products_connections_settings_ozon_store_id", "ozon_store_id"),
    )
