from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String
from core.models.base import Base

class User(Base):
    login: Mapped[str] = mapped_column(String(100), nullable=False)
    current_token: Mapped[str] = mapped_column(String(100), nullable=False)
    credentials_base64: Mapped[str] = mapped_column(String, default="", nullable=True)
    shopozons = relationship(
        "ShopOzon", 
        back_populates="user",
        cascade="all, delete-orphan"
    )
    refresh_tokens = relationship(
        "RefreshToken", 
        back_populates="user", 
        cascade="all, delete-orphan"
    )