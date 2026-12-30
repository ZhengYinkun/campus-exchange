"""后台管理接口：站点概览、用户/物品/举报管理、审计日志与报表导出。"""
import csv
import io
import secrets
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.audit import log_audit
from app.database import get_db
from app.deps import require_admin
from app.models.audit import AuditLog
from app.models.favorite import Favorite
from app.models.item import Item
from app.models.message import Message
from app.models.report import Report
from app.models.user import User
from app.schemas import ItemOut, StatusIn, parse_images
from app.security import hash_password, new_salt

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/statistics")
def statistics(db: Session = Depends(get_db), _: object = Depends(require_admin)):
    on_sale = db.query(Item).filter(Item.status != "草稿")

    items_all = db.query(Item).all()
    on_sale_items = on_sale.all()

    category_counts: dict[str, int] = defaultdict(int)
    campus_counts: dict[str, int] = defaultdict(int)
    for item in on_sale_items:
        category_counts[item.category] += 1
        campus_counts[item.campus] += 1

    # 近 7 天发布趋势：SQL 只聚合出有记录的日期，这里在内存里补零，避免图表缺列。
    today = datetime.now(timezone.utc).date()
    daily_map: dict[str, int] = defaultdict(int)
    for item in items_all:
        if item.created_at is not None:
            day = item.created_at.astimezone(timezone.utc).date().isoformat()
            daily_map[day] += 1
    daily_published = []
    cursor = today - timedelta(days=6)
    for _ in range(7):
        day = cursor.isoformat()
        daily_published.append({"day": day, "count": daily_map.get(day, 0)})
        cursor += timedelta(days=1)

    top_items = sorted(items_all, key=lambda i: i.views or 0, reverse=True)[:10]
    top_list = [
        {
            "id": item.id,
            "title": item.title,
            "category": item.category,
            "price": item.price,
            "campus": item.campus,
            "owner": item.owner,
            "views": item.views or 0,
        }
        for item in top_items
    ]

    return {
        "overview": {
            "items_total": len(items_all),
            "on_sale": len(on_sale_items),
            "favorites_total": db.query(Favorite).count(),
            "messages_total": db.query(Message).count(),
            "users_total": db.query(User).count(),
        },
        "category_distribution": [
            {"category": name, "count": count} for name, count in sorted(category_counts.items())
        ],
        "campus_distribution": [
            {"campus": name, "count": count} for name, count in sorted(campus_counts.items())
        ],
        "daily_published": daily_published,
        "top_items": top_list,
    }


@router.get("/users")
def list_users(db: Session = Depends(get_db), _: object = Depends(require_admin)):
    """站点用户一览：账号、角色、状态、物品数与累计浏览量。"""
    users = db.query(User).order_by(User.id).all()
    item_counts = dict(
        db.query(Item.owner, func.count(Item.id)).group_by(Item.owner).all()
    )
    view_counts = dict(
        db.query(Item.owner, func.coalesce(func.sum(Item.views), 0)).group_by(Item.owner).all()
    )
    return [
        {
            "id": user.id,
            "username": user.username,
            "nickname": user.nickname or user.username,
            "role": user.role,
            "status": user.status,
            "items_count": item_counts.get(user.username, 0),
            "views": view_counts.get(user.username, 0),
        }
        for user in users
    ]


@router.patch("/users/{user_id}/status")
def admin_set_user_status(
    user_id: int,
    status: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """停用或启用用户；管理员账号不可被停用。"""
    if status not in {"active", "disabled"}:
        raise HTTPException(status_code=400, detail="状态不合法")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if user.role == "admin":
        raise HTTPException(status_code=400, detail="管理员账号不可停用")
    user.status = status
    if status == "disabled":
        user.token = None
        user.token_expires_at = None
    log_audit(db, admin.username, "停用" if status == "disabled" else "解禁", "user", user.id, user.username)
    db.commit()
    return {"ok": True, "status": user.status}


@router.post("/users/{user_id}/reset-password")
def admin_reset_password(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """管理员重置用户密码，返回一次性临时密码供转告用户。"""
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    temp_password = secrets.token_urlsafe(6)[:8]
    user.salt = new_salt()
    user.password_hash = hash_password(temp_password, user.salt)
    log_audit(db, admin.username, "重置密码", "user", user.id, user.username)
    db.commit()
    return {"ok": True, "temp_password": temp_password}


@router.get("/users/{user_id}/items", response_model=list[ItemOut])
def admin_user_items(
    user_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(require_admin),
):
    """查看某用户名下含下架、售出、草稿在内的全部物品。"""
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    names = [user.username]
    if user.nickname and user.nickname != user.username:
        names.append(user.nickname)
    rows = (
        db.query(Item)
        .filter(Item.owner.in_(names))
        .order_by(Item.created_at.desc())
        .all()
    )
    for item in rows:
        item.message_count = db.query(Message).filter(Message.item_id == item.id).count()
        item.favorite = False
        item.images = parse_images(item.images)
    return rows


@router.get("/items", response_model=list[ItemOut])
def list_admin_items(db: Session = Depends(get_db), _: object = Depends(require_admin)):
    """后台管理用的全量物品列表，含下架、已售出与草稿。"""
    rows = db.query(Item).order_by(Item.created_at.desc()).all()
    fav_ids = {f.item_id for f in db.query(Favorite).all()}
    for item in rows:
        item.message_count = db.query(Message).filter(Message.item_id == item.id).count()
        item.favorite = item.id in fav_ids
        item.images = parse_images(item.images)
    return rows


@router.patch("/items/{item_id}/status", response_model=ItemOut)
def admin_set_status(
    item_id: int,
    payload: StatusIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    item.status = payload.status
    log_audit(db, admin.username, "调整状态", "item", item_id, f"{item.title} -> {payload.status}")
    db.commit()
    db.refresh(item)
    item.images = parse_images(item.images)
    return item


@router.delete("/items/{item_id}", status_code=204)
def admin_delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    log_audit(db, admin.username, "删除物品", "item", item_id, item.title)
    db.query(Message).filter(Message.item_id == item_id).delete()
    db.query(Favorite).filter(Favorite.item_id == item_id).delete()
    db.query(Report).filter(Report.item_id == item_id).delete()
    db.delete(item)
    db.commit()
    return None


@router.get("/reports")
def list_reports(db: Session = Depends(get_db), _: object = Depends(require_admin)):
    """举报工单列表，按待处理优先、时间倒序排列。"""
    rows = (
        db.query(Report, Item)
        .join(Item, Item.id == Report.item_id)
        .order_by(Report.status == "pending", Report.created_at.desc())
        .all()
    )
    return [
        {
            "id": report.id,
            "item_id": report.item_id,
            "item_title": item.title,
            "reporter": report.reporter,
            "reason": report.reason,
            "detail": report.detail,
            "status": report.status,
            "created_at": report.created_at,
        }
        for report, item in rows
    ]


@router.patch("/reports/{report_id}")
def resolve_report(
    report_id: int,
    action: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """处理举报：resolved 下架被举报物品；dismissed 驳回不处理。"""
    if action not in {"resolved", "dismissed"}:
        raise HTTPException(status_code=400, detail="处理动作不合法")
    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="举报记录不存在")
    report.status = action
    if action == "resolved":
        item = db.get(Item, report.item_id)
        if item is not None:
            item.status = "已下架"
        log_audit(db, admin.username, "处理举报", "report", report_id, f"下架物品 #{report.item_id}")
    else:
        log_audit(db, admin.username, "驳回举报", "report", report_id, report.reason)
    db.commit()
    return {"ok": True, "status": report.status}


@router.get("/audit-logs")
def list_audit_logs(db: Session = Depends(get_db), _: object = Depends(require_admin)):
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(200).all()
    return [
        {
            "id": row.id,
            "actor": row.actor,
            "action": row.action,
            "target_type": row.target_type,
            "target_id": row.target_id,
            "detail": row.detail,
            "created_at": row.created_at,
        }
        for row in rows
    ]


def _csv_response(filename: str, headers: list[str], rows: list[list]) -> Response:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(headers)
    writer.writerows(rows)
    # 加 BOM 让 Excel 正确识别 UTF-8 中文。
    return Response(
        content="\ufeff" + buffer.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@router.get("/export/{kind}")
def export_csv(kind: str, db: Session = Depends(get_db), _: object = Depends(require_admin)):
    """导出物品、留言或用户报表为 CSV。"""
    if kind == "items":
        rows = db.query(Item).order_by(Item.created_at.desc()).all()
        data = [
            [item.id, item.title, item.category, item.price, item.campus, item.owner, item.views, item.status]
            for item in rows
        ]
        return _csv_response("items.csv", ["ID", "标题", "分类", "价格", "校区", "发布者", "浏览量", "状态"], data)
    if kind == "messages":
        rows = db.query(Message).order_by(Message.created_at.desc()).all()
        data = [
            [msg.id, msg.item_id, msg.sender, msg.content, msg.created_at]
            for msg in rows
        ]
        return _csv_response("messages.csv", ["ID", "物品ID", "留言人", "内容", "时间"], data)
    if kind == "users":
        rows = db.query(User).order_by(User.id).all()
        data = [
            [u.id, u.username, u.nickname or u.username, u.role, u.status, u.created_at]
            for u in rows
        ]
        return _csv_response("users.csv", ["ID", "账号", "昵称", "角色", "状态", "注册时间"], data)
    raise HTTPException(status_code=404, detail="导出类型不支持")
