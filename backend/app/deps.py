"""通用依赖：根据请求头中的 Bearer token 解析当前登录用户，并做角色分级。"""
from datetime import datetime, timezone
from typing import Optional
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User


def _token_expired(user: User) -> bool:
    """token 已过期即视为失效；未记录过期时刻的旧数据兼容放行。"""
    if user.token_expires_at is None:
        return False
    return user.token_expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc)


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="未登录或登录已失效")
    token = authorization.split(" ", 1)[1].strip()
    user = db.query(User).filter(User.token == token).first()
    if not user or _token_expired(user):
        raise HTTPException(status_code=401, detail="未登录或登录已失效")
    if user.status == "disabled":
        raise HTTPException(status_code=403, detail="账号已被停用，请联系管理员")
    return user


def get_optional_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """未登录或登录已过期时返回 None，登录时返回当前用户，用于标注收藏状态。"""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    user = db.query(User).filter(User.token == token).first()
    if user is None or _token_expired(user) or user.status == "disabled":
        return None
    return user


def require_admin(current: User = Depends(get_current_user)) -> User:
    """管理员权限校验：普通用户访问后台接口返回 403。"""
    if current.role != "admin":
        raise HTTPException(status_code=403, detail="无管理员权限")
    return current
