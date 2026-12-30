"""留言相关接口：按物品查看留言、楼中楼回复、删除本人留言、我的留言箱。"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.deps import get_current_user, get_optional_user
from app.models.item import Item
from app.models.message import Message
from app.models.user import User
from app.schemas import MessageIn, MessageOut

router = APIRouter(prefix="/api/messages", tags=["messages"])


def _attach(db: Session, msg: Message, current_id: Optional[int]) -> Message:
    """回填被回复留言的昵称与内容，以及所属物品标题。"""
    item = db.get(Item, msg.item_id)
    msg.item_title = item.title if item else ""
    msg.mine = msg.user_id is not None and msg.user_id == current_id
    if msg.reply_to:
        parent = db.get(Message, msg.reply_to)
        if parent is not None:
            msg.reply_sender = parent.sender
            msg.reply_content = parent.content
    return msg


@router.get("/inbox/me", response_model=list[MessageOut])
def my_inbox(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    """聚合与当前用户相关的留言：我发出的，以及我物品下收到的。"""
    owner_names = [current.username]
    if current.nickname and current.nickname != current.username:
        owner_names.append(current.nickname)
    rows = (
        db.query(Message)
        .join(Item, Item.id == Message.item_id)
        .filter(
            (Message.user_id == current.id) | (Item.owner.in_(owner_names))
        )
        .order_by(Message.created_at.desc())
        .all()
    )
    return [_attach(db, msg, current.id) for msg in rows]


@router.get("/{item_id}", response_model=list[MessageOut])
def list_messages(item_id: int, db: Session = Depends(get_db), current: Optional[User] = Depends(get_optional_user)):
    current_id = current.id if current else None
    rows = (
        db.query(Message)
        .filter(Message.item_id == item_id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return [_attach(db, msg, current_id) for msg in rows]


@router.post("/{item_id}", response_model=MessageOut, status_code=201)
def add_message(
    item_id: int,
    payload: MessageIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在，无法留言")
    reply_to = payload.reply_to
    parent = None
    if reply_to is not None:
        parent = db.get(Message, reply_to)
        if parent is None or parent.item_id != item_id:
            raise HTTPException(status_code=400, detail="回复的留言不存在")
    # 署名以后端当前登录用户为准，忽略前端传入的昵称，避免冒名留言。
    message = Message(
        item_id=item_id,
        user_id=current.id,
        sender=current.nickname or current.username,
        content=payload.content,
        reply_to=parent.id if parent else None,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return _attach(db, message, current.id)


@router.delete("/{message_id}", status_code=204)
def delete_message(
    message_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    message = db.get(Message, message_id)
    if not message:
        raise HTTPException(status_code=404, detail="留言不存在")
    owned_by_user = message.user_id is not None and message.user_id == current.id
    owned_by_name = message.sender in (current.nickname, current.username)
    if not owned_by_user and not owned_by_name:
        raise HTTPException(status_code=403, detail="只能删除自己发布的留言")
    # 删除根留言时，连带其回复一并清理。
    db.query(Message).filter(Message.reply_to == message_id).delete()
    db.delete(message)
    db.commit()
    return None
