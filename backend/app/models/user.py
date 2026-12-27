"""用户表模型：用户名加密码哈希登录，token 标识当前会话。"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(30), nullable=False, unique=True, index=True)
    nickname = Column(String(30), nullable=False, default="")
    salt = Column(String(64), nullable=False)
    password_hash = Column(String(128), nullable=False)
    token = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
