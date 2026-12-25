"""物品相关接口：列表、搜索、详情、新增、修改、收藏、删除。"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models.item import Item
from app.models.message import Message
from app.schemas import ItemIn, ItemOut

router = APIRouter(prefix="/api/items", tags=["items"])


@router.get("", response_model=list[ItemOut])
def list_items(
    keyword: Optional[str] = Query(None, description="标题/描述关键词"),
    category: Optional[str] = Query(None, description="分类筛选"),
    campus: Optional[str] = Query(None, description="所在校区筛选"),
    db: Session = Depends(get_db),
):
    """物品列表，支持关键词、分类、校区条件组合筛选。"""
    query = db.query(Item)
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(or_(Item.title.like(like), Item.description.like(like)))
    if category:
        query = query.filter(Item.category == category)
    if campus:
        query = query.filter(Item.campus == campus)
    return query.order_by(Item.created_at.desc()).all()


@router.get("/{item_id}", response_model=ItemOut)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    return item


@router.post("", response_model=ItemOut, status_code=201)
def create_item(payload: ItemIn, db: Session = Depends(get_db)):
    item = Item(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{item_id}", response_model=ItemOut)
def update_item(item_id: int, payload: ItemIn, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    for field, value in payload.model_dump().items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}/favorite", response_model=ItemOut)
def toggle_favorite(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    item.favorite = not item.favorite
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    db.query(Message).filter(Message.item_id == item_id).delete()
    db.delete(item)
    db.commit()
