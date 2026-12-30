"""用户侧举报提交接口：对违规物品提交工单，管理员在后台处理。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.item import Item
from app.models.report import Report
from app.models.user import User
from app.schemas import ReportIn

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/{item_id}", status_code=201)
def submit_report(
    item_id: int,
    payload: ReportIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    db.add(
        Report(
            item_id=item_id,
            reporter_id=current.id,
            reporter=current.nickname or current.username,
            reason=payload.reason,
            detail=payload.detail,
        )
    )
    db.commit()
    return {"ok": True, "message": "举报已提交，管理员会尽快处理"}
