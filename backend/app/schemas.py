"""请求与响应的数据校验模型（Pydantic）。"""
import json
import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator

# 允许中文、字母、数字、下划线、短横；昵称/用户名不混入特殊符号或脚本标签。
_NAME_PATTERN = re.compile(r"[^\u4e00-\u9fa5A-Za-z0-9_\-]")
# 控制字符（换行、制表之外的 C0 控制符）在入库前清除。
_CTRL_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

# 物品可流转状态；草稿仅本人可见。
ALLOWED_STATUS = {"在售", "已售出", "已下架", "草稿"}
# 后台允许的物品分类，与前端筛选项保持一致。
ALLOWED_CATEGORIES = {"教材书籍", "生活用品", "数码电子", "运动户外", "交通工具"}
# 图片以 base64 dataURL 入库，限制单张字符长度，避免过大内容落库。
IMAGE_MAX_CHARS = 400_000
# 详细图最多张数，封面图单独占用 image 字段。
MAX_DETAIL_IMAGES = 6
# 二手价/原价上限，超出视为异常输入。
PRICE_MAX = 100_000


def _clean_text(value: str) -> str:
    if value is None:
        return value
    return _CTRL_PATTERN.sub("", value).strip()


def _clean_name(value: str) -> str:
    return _clean_text(value)


class ItemIn(BaseModel):
    title: str = Field("", max_length=100)
    description: str = Field("", max_length=1000)
    category: str = Field("", max_length=30)
    price: float = Field(0, ge=0, le=PRICE_MAX)
    original_price: float = Field(0, ge=0, le=PRICE_MAX)
    campus: str = Field("", max_length=20)
    condition: str = Field("九成新")
    owner: str = Field("", max_length=30)
    contact: str = Field("", max_length=50)
    image: str = Field("", max_length=IMAGE_MAX_CHARS)
    images: list[str] = Field(default_factory=list)
    status: str = Field("在售")

    @field_validator("title", "description", "category", "campus", "condition", "contact", "status")
    @classmethod
    def _strip_text(cls, value: str) -> str:
        return _clean_text(value)

    @field_validator("category")
    @classmethod
    def _check_category(cls, value: str) -> str:
        if value and value not in ALLOWED_CATEGORIES:
            raise ValueError("物品分类不合法")
        return value

    @field_validator("status")
    @classmethod
    def _check_status(cls, value: str) -> str:
        if value not in ALLOWED_STATUS:
            raise ValueError("物品状态不合法")
        return value

    @field_validator("image")
    @classmethod
    def _check_image(cls, value: str) -> str:
        if not value:
            return value
        if not _is_valid_image(value):
            raise ValueError("图片格式不符")
        if len(value) > IMAGE_MAX_CHARS:
            raise ValueError("图片大小超出限制")
        return value

    @field_validator("images")
    @classmethod
    def _check_images(cls, value: list[str]) -> list[str]:
        if len(value) > MAX_DETAIL_IMAGES:
            raise ValueError("详细图最多上传 6 张")
        for item in value:
            if not _is_valid_image(item):
                raise ValueError("图片格式不符")
            if len(item) > IMAGE_MAX_CHARS:
                raise ValueError("图片大小超出限制")
        return value


def _is_valid_image(value: str) -> bool:
    if not value:
        return True
    is_data_url = value.startswith("data:image/")
    is_url = value.startswith("/") or value.startswith("http://") or value.startswith("https://")
    return is_data_url or is_url


class ItemOut(ItemIn):
    id: int
    favorite: bool = False
    views: int = 0
    message_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


def parse_images(raw: Optional[str]) -> list[str]:
    """把库存的 JSON 数组字符串还原成图片列表。"""
    if not raw:
        return []
    try:
        data = json.loads(raw)
        return [x for x in data if isinstance(x, str)]
    except (ValueError, TypeError):
        return []


class LoginIn(BaseModel):
    username: str = Field(..., min_length=1, max_length=30)
    password: str = Field(..., min_length=6, max_length=64)

    @field_validator("username")
    @classmethod
    def _clean_username(cls, value: str) -> str:
        cleaned = _clean_name(value)
        if _NAME_PATTERN.search(cleaned):
            raise ValueError("用户名只能包含中文、字母、数字、下划线或短横")
        return cleaned


class LoginOut(BaseModel):
    username: str
    nickname: str = ""
    token: str
    role: str = "user"
    show_favorites: bool = True
    show_messages: bool = True

    model_config = {"from_attributes": True}


class ProfileIn(BaseModel):
    nickname: Optional[str] = Field(None, min_length=1, max_length=30)
    old_password: Optional[str] = Field(None, max_length=64)
    new_password: Optional[str] = Field(None, min_length=6, max_length=64)
    show_favorites: Optional[bool] = None
    show_messages: Optional[bool] = None

    @field_validator("nickname")
    @classmethod
    def _clean_nickname(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        cleaned = _clean_name(value)
        if _NAME_PATTERN.search(cleaned):
            raise ValueError("昵称只能包含中文、字母、数字、下划线或短横")
        return cleaned


class PublicProfileOut(BaseModel):
    username: str
    nickname: str = ""
    show_favorites: bool = True
    show_messages: bool = True
    on_sale: int = 0
    favorites_count: int = 0
    messages_count: int = 0

    model_config = {"from_attributes": True}


class StatusIn(BaseModel):
    status: str = Field(...)

    @field_validator("status")
    @classmethod
    def _check_status(cls, value: str) -> str:
        if value not in ALLOWED_STATUS:
            raise ValueError("物品状态不合法")
        return value


class MessageIn(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)
    reply_to: Optional[int] = None

    @field_validator("content")
    @classmethod
    def _strip_message(cls, value: str) -> str:
        cleaned = _clean_text(value)
        if not cleaned:
            raise ValueError("内容不能为空")
        return cleaned


class MessageOut(BaseModel):
    id: int
    item_id: int
    item_title: Optional[str] = None
    sender: str
    content: str
    reply_to: Optional[int] = None
    reply_sender: Optional[str] = None
    reply_content: Optional[str] = None
    mine: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


REPORT_REASONS = {"商品描述不符", "虚假交易", "违禁物品", "联系方式违规", "其他"}


class ReportIn(BaseModel):
    reason: str = Field("", max_length=30)
    detail: str = Field("", max_length=300)

    @field_validator("reason", "detail")
    @classmethod
    def _strip_report(cls, value: str) -> str:
        return _clean_text(value)

    @field_validator("reason")
    @classmethod
    def _check_reason(cls, value: str) -> str:
        if value not in REPORT_REASONS:
            raise ValueError("举报原因不合法")
        return value


class ReportOut(BaseModel):
    id: int
    item_id: int
    item_title: str
    reporter: str
    reason: str
    detail: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AuditOut(BaseModel):
    id: int
    actor: str
    action: str
    target_type: str
    target_id: int
    detail: str
    created_at: datetime

    model_config = {"from_attributes": True}
