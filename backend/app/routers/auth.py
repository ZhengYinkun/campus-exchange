"""认证路由：账号密码登录，账号不存在时自动注册，token 标识会话。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.user import User
from app.schemas import LoginIn, LoginOut, ProfileIn
from app.security import hash_password, new_salt, new_token, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/account", response_model=LoginOut)
def account(payload: LoginIn, db: Session = Depends(get_db)):
    """账号不存在则自动注册；已存在则校验密码后登录。"""
    user = db.query(User).filter(User.username == payload.username).first()
    if user is None:
        salt = new_salt()
        user = User(
            username=payload.username,
            nickname=payload.username,
            salt=salt,
            password_hash=hash_password(payload.password, salt),
            token=new_token(),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        if not verify_password(payload.password, user.salt, user.password_hash):
            raise HTTPException(status_code=401, detail="用户名或密码错误")
        user.token = new_token()
        db.commit()
        db.refresh(user)
    return user


@router.get("/me", response_model=LoginOut)
def me(current: User = Depends(get_current_user)):
    return current


@router.patch("/profile", response_model=LoginOut)
def update_profile(
    payload: ProfileIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    """修改个人昵称；校验旧密码后设置新密码。"""
    if not payload.nickname and not payload.new_password:
        raise HTTPException(status_code=400, detail="没有需要修改的内容")
    if payload.nickname:
        current.nickname = payload.nickname.strip()
    if payload.new_password:
        if not payload.old_password:
            raise HTTPException(status_code=400, detail="修改密码需填写旧密码")
        if not verify_password(payload.old_password, current.salt, current.password_hash):
            raise HTTPException(status_code=401, detail="旧密码不正确")
        current.salt = new_salt()
        current.password_hash = hash_password(payload.new_password, current.salt)
    db.commit()
    db.refresh(current)
    return current


@router.post("/logout")
def logout(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    current.token = None
    db.commit()
    return {"ok": True}
