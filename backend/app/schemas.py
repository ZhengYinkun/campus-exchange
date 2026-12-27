"""请求与响应的数据校验模型（Pydantic）。"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ItemIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: str = Field("", max_length=1000)
    category: str = Field(..., min_length=1, max_length=30)
    price: float = Field(ge=0)
    original_price: float = Field(0, ge=0)
    campus: str = Field(..., min_length=1, max_length=20)
    condition: str = Field("九成新")
    owner: str = Field("", max_length=30)
    contact: str = Field("", max_length=50)
    image: str = Field("", max_length=200_000)
    status: str = Field("在售")


class ItemOut(ItemIn):
    id: int
    favorite: bool = False
    views: int = 0
    message_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginIn(BaseModel):
    username: str = Field(..., min_length=1, max_length=30)
    password: str = Field(..., min_length=1, max_length=64)


class LoginOut(BaseModel):
    username: str
    nickname: str = ""
    token: str

    model_config = {"from_attributes": True}


class ProfileIn(BaseModel):
    nickname: Optional[str] = Field(None, min_length=1, max_length=30)
    old_password: Optional[str] = Field(None, max_length=64)
    new_password: Optional[str] = Field(None, min_length=6, max_length=64)


class MessageIn(BaseModel):
    sender: str = Field(..., min_length=1, max_length=30)
    content: str = Field(..., min_length=1, max_length=500)


class MessageOut(MessageIn):
    id: int
    item_id: int
    created_at: datetime

    model_config = {"from_attributes": True}
