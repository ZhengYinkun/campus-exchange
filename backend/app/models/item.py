"""二手物品数据表模型。"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean
from app.database import Base


class Item(Base):
    """一条二手物品发布记录。"""

    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False, index=True)
    description = Column(Text, default="")
    category = Column(String(30), nullable=False, index=True)
    price = Column(Float, nullable=False, default=0.0)
    original_price = Column(Float, nullable=False, default=0.0)  # 全新时的原价，用于对比展示
    campus = Column(String(20), nullable=False, index=True, default="东校区")  # 所在校区
    condition = Column(String(20), default="九成新")  # 成色：全新/九成新/八成新/有磨损
    owner = Column(String(30), nullable=False, index=True)
    contact = Column(String(50), default="")
    image = Column(Text, default="")  # 封面图，兼容旧数据与种子数据
    images = Column(Text, default="")  # 详细图，JSON 数组字符串
    views = Column(Integer, default=0)  # 浏览次数，作为热度依据
    status = Column(String(20), default="在售")  # 在售/已售出/已下架/草稿
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
