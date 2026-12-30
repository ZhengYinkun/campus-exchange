"""用户表模型：用户名加密码哈希登录，token 标识当前会话。"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(30), nullable=False, unique=True, index=True)
    nickname = Column(String(30), nullable=False, default="")
    salt = Column(String(64), nullable=False)
    password_hash = Column(String(128), nullable=False)
    token = Column(String(64), nullable=True, index=True)
    token_expires_at = Column(DateTime, nullable=True)
    role = Column(String(20), nullable=False, default="user")  # user/admin
    status = Column(String(20), nullable=False, default="active")  # active/disabled
    # 主页隐私：是否对外展示收藏与留言模块。
    show_favorites = Column(Boolean, nullable=False, default=True)
    show_messages = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
