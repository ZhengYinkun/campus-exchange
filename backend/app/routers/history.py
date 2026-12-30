"""浏览历史接口：查看当前用户最近浏览的物品、清空历史。"""
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models.favorite import Favorite
from app.models.history import BrowseHistory
from app.models.item import Item
from app.models.message import Message
from app.models.user import User
from app.schemas import ItemOut, parse_images

router = APIRouter(prefix="/api/history", tags=["history"])


def _to_out(db: Session, item: Item, fav_ids: set[int]) -> ItemOut:
    item.message_count = db.query(Message).filter(Message.item_id == item.id).count()
    item.favorite = item.id in fav_ids
    item.images = parse_images(item.images)
    return item


@router.get("", response_model=list[ItemOut])
def list_history(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    rows = (
        db.query(BrowseHistory, Item)
        .join(Item, Item.id == BrowseHistory.item_id)
        .filter(BrowseHistory.user_id == current.id)
        .order_by(BrowseHistory.created_at.desc())
        .all()
    )
    fav_ids = {
        f.item_id for f in db.query(Favorite).filter(Favorite.user_id == current.id).all()
    }
    return [_to_out(db, item, fav_ids) for _, item in rows]


@router.delete("", status_code=204)
def clear_history(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    db.query(BrowseHistory).filter(BrowseHistory.user_id == current.id).delete()
    db.commit()
    return None
