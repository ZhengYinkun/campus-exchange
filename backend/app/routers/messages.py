"""留言相关接口：按物品查看留言、发表留言、删除本人留言。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.item import Item
from app.models.message import Message
from app.models.user import User
from app.schemas import MessageIn, MessageOut

router = APIRouter(prefix="/api/messages", tags=["messages"])


@router.get("/{item_id}", response_model=list[MessageOut])
def list_messages(item_id: int, db: Session = Depends(get_db)):
    return db.query(Message).filter(Message.item_id == item_id).order_by(Message.created_at.asc()).all()


@router.post("/{item_id}", response_model=MessageOut, status_code=201)
def add_message(item_id: int, payload: MessageIn, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在，无法留言")
    message = Message(item_id=item_id, **payload.model_dump())
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


@router.delete("/{message_id}", status_code=204)
def delete_message(
    message_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    message = db.get(Message, message_id)
    if not message:
        raise HTTPException(status_code=404, detail="留言不存在")
    if message.sender not in (current.nickname, current.username):
        raise HTTPException(status_code=403, detail="只能删除自己发布的留言")
    db.delete(message)
    db.commit()
    return None
