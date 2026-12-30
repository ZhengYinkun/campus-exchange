"""公开主页接口：他人可见的发布、收藏与留言，按隐私开关隔离。"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.favorite import Favorite
from app.models.history import BrowseHistory  # noqa: F401  保证表已注册
from app.models.item import Item
from app.models.message import Message
from app.models.user import User
from app.schemas import ItemOut, MessageOut, PublicProfileOut, parse_images

router = APIRouter(prefix="/api/users", tags=["users"])


def _resolve_user(db: Session, username: str) -> User:
    """按登录名或昵称定位用户；物品 owner 字段存的是昵称。"""
    user = (
        db.query(User)
        .filter((User.username == username) | (User.nickname == username))
        .first()
    )
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


def _owner_names(user: User) -> list[str]:
    """物品 owner 可能存用户名或昵称，两种都纳入匹配。"""
    names = [user.username]
    if user.nickname and user.nickname != user.username:
        names.append(user.nickname)
    return names


def _decorate(db: Session, item: Item) -> ItemOut:
    item.message_count = db.query(Message).filter(Message.item_id == item.id).count()
    item.favorite = False
    item.images = parse_images(item.images)
    item.contact = ""
    return item


@router.get("/{username}", response_model=PublicProfileOut)
def profile(username: str, db: Session = Depends(get_db)):
    user = _resolve_user(db, username)
    names = _owner_names(user)
    on_sale = db.query(Item).filter(Item.owner.in_(names), Item.status == "在售").count()
    fav_count = db.query(Favorite).filter(Favorite.user_id == user.id).count()
    msg_count = db.query(Message).filter(Message.sender.in_(names)).count()
    return PublicProfileOut(
        username=user.username,
        nickname=user.nickname or user.username,
        show_favorites=user.show_favorites,
        show_messages=user.show_messages,
        on_sale=on_sale,
        favorites_count=fav_count,
        messages_count=msg_count,
    )


@router.get("/{username}/items", response_model=list[ItemOut])
def public_items(username: str, db: Session = Depends(get_db)):
    user = _resolve_user(db, username)
    names = _owner_names(user)
    rows = (
        db.query(Item)
        .filter(Item.owner.in_(names), Item.status == "在售")
        .order_by(Item.created_at.desc())
        .all()
    )
    return [_decorate(db, item) for item in rows]


@router.get("/{username}/favorites", response_model=list[ItemOut])
def public_favorites(username: str, db: Session = Depends(get_db)):
    user = _resolve_user(db, username)
    if not user.show_favorites:
        raise HTTPException(status_code=403, detail="该用户已隐藏收藏")
    rows = (
        db.query(Favorite, Item)
        .join(Item, Item.id == Favorite.item_id)
        .filter(Favorite.user_id == user.id, Item.status == "在售")
        .order_by(Favorite.created_at.desc())
        .all()
    )
    return [_decorate(db, item) for _, item in rows]


@router.get("/{username}/messages", response_model=list[MessageOut])
def public_messages(username: str, db: Session = Depends(get_db)):
    user = _resolve_user(db, username)
    if not user.show_messages:
        raise HTTPException(status_code=403, detail="该用户已隐藏留言")
    names = _owner_names(user)
    rows = (
        db.query(Message)
        .filter(Message.sender.in_(names))
        .order_by(Message.created_at.desc())
        .all()
    )
    result = []
    for msg in rows:
        item = db.get(Item, msg.item_id)
        msg.item_title = item.title if item else ""
        msg.mine = False
        if msg.reply_to:
            parent = db.get(Message, msg.reply_to)
            if parent is not None:
                msg.reply_sender = parent.sender
                msg.reply_content = parent.content
        result.append(msg)
    return result
