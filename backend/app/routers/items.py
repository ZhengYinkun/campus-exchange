"""物品相关接口：列表、搜索、详情、新增、修改、收藏、删除、排序筛选。"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, get_optional_user
from app.models.favorite import Favorite
from app.models.item import Item
from app.models.message import Message
from app.models.user import User
from app.schemas import ItemIn, ItemOut

router = APIRouter(prefix="/api/items", tags=["items"])

SORT_OPTIONS = {
    "views", "messages", "likes", "latest", "earliest", "price_desc", "price_asc"
}


def _sort_query(query, sort: str):
    # 热度、时间类排序主项相同时，按价格从低到高；价格类排序相同时，按浏览量从高到低。
    if sort == "views":
        return query.order_by(Item.views.desc(), Item.price.asc())
    if sort == "messages":
        return query.order_by(func.count(Message.id).desc(), Item.price.asc())
    if sort == "likes":
        return query.order_by(Item.views.desc(), Item.price.asc())
    if sort == "earliest":
        return query.order_by(Item.created_at.asc(), Item.price.asc())
    if sort == "price_desc":
        return query.order_by(Item.price.desc(), Item.views.desc())
    if sort == "price_asc":
        return query.order_by(Item.price.asc(), Item.views.desc())
    return query.order_by(Item.created_at.desc(), Item.price.asc())


@router.get("", response_model=list[ItemOut])
def list_items(
    keyword: Optional[str] = Query(None, description="标题/描述关键词"),
    category: Optional[str] = Query(None, description="分类筛选"),
    campus: Optional[str] = Query(None, description="所在校区筛选"),
    owner: Optional[str] = Query(None, description="发布者昵称（我的发布）"),
    favorite: Optional[bool] = Query(None, description="只看当前用户已收藏"),
    status: Optional[str] = Query(None, description="物品状态（在售/草稿）"),
    sort: str = Query("latest", description="排序方式"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    db: Session = Depends(get_db),
    current: Optional[User] = Depends(get_optional_user),
):
    """物品列表，支持关键词、分类、校区、发布者组合筛选与排序、价格区间。"""
    query = (
        db.query(Item, func.count(Message.id).label("msg_count"))
        .outerjoin(Message, Message.item_id == Item.id)
        .group_by(Item.id)
    )
    if keyword:
        like = f"%{keyword}%"
        query = query.filter(or_(Item.title.like(like), Item.description.like(like)))
    if category:
        query = query.filter(Item.category == category)
    if campus:
        query = query.filter(Item.campus == campus)
    if owner:
        query = query.filter(Item.owner == owner)
    if status == "草稿":
        # 草稿按登录用户隔离，仅返回本人保存的草稿。
        if current is None:
            return []
        query = query.filter(Item.status == "草稿", Item.owner == current.username)
    elif status:
        query = query.filter(Item.status == status)
    else:
        # 普通列表默认不展示草稿。
        query = query.filter(Item.status != "草稿")
    if favorite is not None and favorite:
        # 我的收藏按当前登录用户隔离；未登录时返回空列表。
        if current is None:
            return []
        query = query.join(Favorite, Favorite.item_id == Item.id).filter(
            Favorite.user_id == current.id
        )
    if min_price is not None:
        query = query.filter(Item.price >= min_price)
    if max_price is not None:
        query = query.filter(Item.price <= max_price)
    if sort in SORT_OPTIONS:
        query = _sort_query(query, sort)

    fav_ids = set()
    if current is not None:
        fav_ids = {
            f.item_id
            for f in db.query(Favorite).filter(Favorite.user_id == current.id).all()
        }

    rows = query.all()
    result = []
    for item, msg_count in rows:
        item.message_count = msg_count
        item.favorite = item.id in fav_ids
        result.append(item)
    return result


@router.get("/{item_id}", response_model=ItemOut)
def get_item(
    item_id: int,
    db: Session = Depends(get_db),
    current: Optional[User] = Depends(get_optional_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    item.views = (item.views or 0) + 1
    item.message_count = db.query(Message).filter(Message.item_id == item_id).count()
    if current is not None:
        fav = (
            db.query(Favorite)
            .filter(Favorite.user_id == current.id, Favorite.item_id == item_id)
            .first()
        )
        item.favorite = fav is not None
    else:
        item.favorite = False
    db.commit()
    db.refresh(item)
    return item


@router.post("", response_model=ItemOut, status_code=201)
def create_item(
    payload: ItemIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    data = payload.model_dump()
    data["owner"] = current.username
    # 同一卖家之前发布过物品时，新物品沿用其已有校区，保证同卖家物品在同一校区。
    prev = (
        db.query(Item)
        .filter(Item.owner == current.username)
        .order_by(Item.created_at.desc())
        .first()
    )
    if prev is not None:
        data["campus"] = prev.campus
    item = Item(**data)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.put("/{item_id}", response_model=ItemOut)
def update_item(
    item_id: int,
    payload: ItemIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    if item.owner != current.username:
        raise HTTPException(status_code=403, detail="只能修改自己发布的物品")
    # 该卖家已有其他物品时，校区与已有校区保持一致，避免同卖家跨校区。
    other = (
        db.query(Item)
        .filter(Item.owner == current.username, Item.id != item_id)
        .first()
    )
    campus = other.campus if other is not None else payload.campus
    for field, value in payload.model_dump().items():
        if field == "campus":
            setattr(item, field, campus)
        else:
            setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}/favorite", response_model=ItemOut)
def toggle_favorite(
    item_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    fav = (
        db.query(Favorite)
        .filter(Favorite.user_id == current.id, Favorite.item_id == item_id)
        .first()
    )
    if fav is not None:
        db.delete(fav)
        liked = False
    else:
        db.add(Favorite(user_id=current.id, item_id=item_id))
        liked = True
    db.commit()
    item.favorite = liked
    item.message_count = db.query(Message).filter(Message.item_id == item_id).count()
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    if item.owner != current.username:
        raise HTTPException(status_code=403, detail="只能删除自己发布的物品")
    db.query(Message).filter(Message.item_id == item_id).delete()
    db.query(Favorite).filter(Favorite.item_id == item_id).delete()
    db.delete(item)
    db.commit()
