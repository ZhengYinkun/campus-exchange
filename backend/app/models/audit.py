"""后台操作审计日志：记录管理员对物品、用户、举报的处置动作。"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime
from app.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor = Column(String(30), nullable=False)
    action = Column(String(30), nullable=False)  # 下架/删除/封禁/解禁/重置密码/处理举报
    target_type = Column(String(20), nullable=False)  # item/user/report
    target_id = Column(Integer, nullable=False, default=0)
    detail = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
