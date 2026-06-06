from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any, Tuple
from enum import Enum
from datetime import time
from pydantic import BaseModel, Field, field_validator


class ShopBase(BaseModel):
    name: str

class ShopCreate(ShopBase):
    pass

class ShopOzonUpdate(BaseModel):
    name: Optional[str] = None
    client_id: Optional[str] = None
    api_key: Optional[str] = None
    logistic_model: Optional[str] = None
    is_active: Optional[bool] = None

class ShopCreateResponse(ShopBase):
    shop_id: int
    is_active: bool
    type_store: str
    logistic_model: str
    api_confirm: bool
    client_id: str
    api_key: str
    message: str


class ShopPublic(ShopBase):
    shop_id: int
    is_active: bool
    api_confirm: bool
    client_id: str
    api_key: str
    message: str