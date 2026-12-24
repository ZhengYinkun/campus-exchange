"""留言相关接口：按物品查看留言、发表留言。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.item import Item
from app.models.message import Message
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
