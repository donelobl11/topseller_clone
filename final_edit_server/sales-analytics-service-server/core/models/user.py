from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String
from core.db import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(100), nullable=False)
    credentials_base64: Mapped[str] = mapped_column(String, server_default="", default="", nullable=True)
    ozon_stores = relationship(
        "OzonStore", 
        back_populates="user",
        cascade="all, delete-orphan"
    )
    refresh_tokens = relationship(
        "RefreshToken", 
        back_populates="user", 
        cascade="all, delete-orphan"
    )