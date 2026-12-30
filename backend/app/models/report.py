"""物品举报表：用户提交违规物品举报，管理员在后台处理。"""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from app.database import Base


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    reporter = Column(String(30), nullable=False)
    reason = Column(String(30), nullable=False)
    detail = Column(Text, default="")
    status = Column(String(20), nullable=False, default="pending")  # pending/resolved/dismissed
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (Index("ix_report_item_status", "item_id", "status"),)
