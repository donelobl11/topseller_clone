from sqlalchemy import String, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.models.base import Base
from sqlalchemy.dialects.postgresql import JSONB 
from sqlalchemy import text
from sqlalchemy.ext.mutable import MutableDict

class ProductsConnectionsSettings(Base):
    __tablename__ = "products_connections_settings"

    # связь 1:1 (уникальный FK)
    shop_ozon_id: Mapped[int] = mapped_column(
        ForeignKey("shopozons.id", ondelete="CASCADE"),
        nullable=False,
        unique=True
    )
    shop_ozon = relationship("ShopOzon", back_populates="products_connections_settings")

    get_product_data_from_ozon: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    link_recreate_only_specific_products: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    check_only_new_products: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    dont_want_to_use_product_links: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    settings_for_linking_products_ozon: Mapped[str] = mapped_column(String, default="Артикул", nullable=False)
    settings_for_linking_products_ms: Mapped[str] = mapped_column(String, default="Код", nullable=False)
    i_use_product_sets: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    i_use_packaging_in_products: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    add_archived_products_to_the_link_table: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    do_not_link_products: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    use_multiple_articles: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


    
