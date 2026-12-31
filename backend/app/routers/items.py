"""物品相关接口：列表、搜索、详情、新增、修改、收藏、删除、排序筛选。"""
import json
import re
from collections import Counter
from datetime import datetime, timezone, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user, get_optional_user
from app.models.favorite import Favorite
from app.models.history import BrowseHistory
from app.models.item import Item
from app.models.message import Message
from app.models.user import User
from app.schemas import ItemIn, ItemOut, StatusIn, parse_images

router = APIRouter(prefix="/api/items", tags=["items"])

SORT_OPTIONS = {
    "views", "messages", "likes", "latest", "earliest", "price_desc", "price_asc"
}

# 每页条数上限；超出范围的分页参数回落默认值，避免脏参数导致异常。
MAX_PAGE_SIZE = 50
# 同一物品短时间内重复进入详情页，浏览量只计一次，避免刷新刷量。
VIEW_DEDUP_WINDOW = timedelta(seconds=30)
_recent_views: dict[int, datetime] = {}


def _record_history(db: Session, user_id: int, item_id: int) -> None:
    """记录一次浏览：同一物品重复浏览只刷新最近浏览时间。"""
    record = (
        db.query(BrowseHistory)
        .filter(BrowseHistory.user_id == user_id, BrowseHistory.item_id == item_id)
        .first()
    )
    if record is not None:
        record.created_at = datetime.now(timezone.utc)
    else:
        db.add(BrowseHistory(user_id=user_id, item_id=item_id))


def _owner_names(current: User) -> list[str]:
    """物品 owner 可能存用户名或昵称，两种都纳入归属判断。"""
    names = [current.username]
    if current.nickname and current.nickname != current.username:
        names.append(current.nickname)
    return names


def _decorate_item(item: Item, msg_count: int, fav_ids: set[int], contact_visible: bool) -> Item:
    """填充列表展示所需的派生字段；未登录时剥离联系方式，图片还原为列表。"""
    item.message_count = msg_count
    item.favorite = item.id in fav_ids
    item.images = parse_images(item.images)
    if not contact_visible:
        item.contact = ""
    return item


def _sort_query(query, sort: str):
    # 热度、时间类排序主项相同时，按价格从低到高；价格类排序相同时，按浏览量从高到低。
    if sort == "views":
        return query.order_by(Item.views.desc(), Item.price.asc())
    if sort == "messages":
        return query.order_by(func.count(Message.id).desc(), Item.price.asc())
    if sort == "likes":
        return query.order_by(func.count(Favorite.id).desc(), Item.price.asc())
    if sort == "earliest":
        return query.order_by(Item.created_at.asc(), Item.price.asc())
    if sort == "price_desc":
        return query.order_by(Item.price.desc(), Item.views.desc())
    if sort == "price_asc":
        return query.order_by(Item.price.asc(), Item.views.desc())
    return query.order_by(Item.created_at.desc(), Item.price.asc())


STOP_BIGRAMS = {"的", "了", "与", "和", "是", "一", "个", "件", "台", "本", "套", "款", "用", "出"}

CAMPUSES = ["河源校区", "东校区", "西校区", "北校区", "白云校区"]


@router.get("/stats")
def home_stats(db: Session = Depends(get_db)):
    """首页看板的全量在售统计，不随当前筛选条件变化。"""
    rows = db.query(Item).filter(Item.status == "在售").all()
    campus_counts: dict[str, int] = {c: 0 for c in CAMPUSES}
    for it in rows:
        campus_counts[it.campus] = campus_counts.get(it.campus, 0) + 1
    return {"total": len(rows), "campus_counts": campus_counts}


@router.get("/hot-keywords")
def hot_keywords(db: Session = Depends(get_db), limit: int = 8):
    """统计在售物品标题中的高频两字词，作为热门搜索词。"""
    rows = db.query(Item.title).filter(Item.status == "在售").all()
    counter: Counter[str] = Counter()
    for (title,) in rows:
        for chunk in re.findall(r"[\u4e00-\u9fa5A-Za-z0-9]+", title or ""):
            for i in range(len(chunk) - 1):
                gram = chunk[i : i + 2]
                if gram not in STOP_BIGRAMS:
                    counter[gram] += 1
    return [word for word, _ in counter.most_common(limit)]


@router.get("", response_model=list[ItemOut])
def list_items(
    response: Response,
    keyword: Optional[str] = Query(None, description="标题/描述关键词"),
    category: Optional[str] = Query(None, description="分类筛选"),
    campus: Optional[str] = Query(None, description="所在校区筛选"),
    owner: Optional[str] = Query(None, description="发布者昵称（我的发布）"),
    favorite: Optional[bool] = Query(None, description="只看当前用户已收藏"),
    status: Optional[str] = Query(None, description="物品状态（在售/草稿）"),
    sort: str = Query("latest", description="排序方式"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    page: Optional[int] = Query(None, description="页码，从 1 开始"),
    page_size: Optional[int] = Query(None, description="每页条数，0 表示不分页"),
    db: Session = Depends(get_db),
    current: Optional[User] = Depends(get_optional_user),
):
    """物品列表，支持关键词、分类、校区、发布者组合筛选与排序、价格区间、分页。"""
    keyword = (keyword or "")[:100]

    def apply(q):
        if keyword:
            like = f"%{keyword}%"
            q = q.filter(or_(Item.title.like(like), Item.description.like(like)))
        if category:
            q = q.filter(Item.category == category)
        if campus:
            q = q.filter(Item.campus == campus)
        my_names = [current.username, current.nickname] if current else []
        if owner and current and owner == current.username:
            q = q.filter(Item.owner.in_(my_names))
        elif owner:
            q = q.filter(Item.owner == owner)
        if status == "草稿":
            # 草稿按登录用户隔离，仅返回本人保存的草稿。
            if current is None:
                response.headers["X-Total-Count"] = "0"
                return None
            q = q.filter(Item.status == "草稿", Item.owner.in_(my_names))
        elif status:
            q = q.filter(Item.status == status)
        elif favorite:
            # 我的收藏保留已收藏的全部状态（含已售出/已下架）。
            if current is not None and owner == current.username:
                q = q.filter(Item.owner.in_(my_names))
        else:
            # 公开列表仅展示在售；本人发布的物品在“我的发布”里可见已售出/已下架，不含草稿。
            if current is not None and owner == current.username:
                q = q.filter(Item.owner.in_(my_names), Item.status != "草稿")
            else:
                q = q.filter(Item.status == "在售")
        if favorite is not None and favorite:
            # 我的收藏按当前登录用户隔离；未登录时返回空列表。
            if current is None:
                response.headers["X-Total-Count"] = "0"
                return None
            fav_item_ids = {
                f.item_id
                for f in db.query(Favorite).filter(Favorite.user_id == current.id).all()
            }
            q = q.filter(Item.id.in_(fav_item_ids))
        if min_price is not None:
            q = q.filter(Item.price >= min_price)
        if max_price is not None:
            q = q.filter(Item.price <= max_price)
        return q

    count_query = apply(db.query(func.count(Item.id)))
    if count_query is None:
        return []
    total = count_query.scalar()

    list_query = apply(
        db.query(Item, func.count(Message.id), func.count(Favorite.id))
        .outerjoin(Message, Message.item_id == Item.id)
        .outerjoin(Favorite, Favorite.item_id == Item.id)
        .group_by(Item.id)
    )
    if sort in SORT_OPTIONS:
        list_query = _sort_query(list_query, sort)

    # 分页参数兜底：非法或缺省时回落默认值；page_size 为 0 时返回全量。
    page = max(1, page or 1)
    if page_size is None or page_size < 0 or page_size > MAX_PAGE_SIZE:
        page_size = 0
    if page_size > 0:
        list_query = list_query.offset((page - 1) * page_size).limit(page_size)

    rows = list_query.all()

    fav_ids = set()
    if current is not None:
        fav_ids = {
            f.item_id
            for f in db.query(Favorite).filter(Favorite.user_id == current.id).all()
        }

    contact_visible = current is not None
    result = [
        _decorate_item(item, msg_count, fav_ids, contact_visible)
        for item, msg_count, _fav_count in rows
    ]

    response.headers["X-Total-Count"] = str(total)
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
    now = datetime.now(timezone.utc)
    last_viewed = _recent_views.get(item_id)
    if last_viewed is None or now - last_viewed > VIEW_DEDUP_WINDOW:
        item.views = (item.views or 0) + 1
        _recent_views[item_id] = now
    fav = None
    if current is not None:
        fav = (
            db.query(Favorite)
            .filter(Favorite.user_id == current.id, Favorite.item_id == item_id)
            .first()
        )
        _record_history(db, current.id, item_id)
    db.commit()
    db.refresh(item)
    msg_count = db.query(Message).filter(Message.item_id == item_id).count()
    fav_ids = {item_id} if fav is not None else set()
    return _decorate_item(item, msg_count, fav_ids, current is not None)


@router.post("", response_model=ItemOut, status_code=201)
def create_item(
    payload: ItemIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    data = payload.model_dump()
    if data["status"] == "在售" and not data["image"]:
        raise HTTPException(status_code=400, detail="发布物品需上传封面图")
    data["images"] = json.dumps(data.get("images", []), ensure_ascii=False)
    data["owner"] = current.nickname or current.username
    # 同一卖家之前发布过物品时，新物品沿用其已有校区，保证同卖家物品在同一校区。
    prev = (
        db.query(Item)
        .filter(Item.owner.in_(_owner_names(current)))
        .order_by(Item.created_at.desc())
        .first()
    )
    if prev is not None:
        data["campus"] = prev.campus
    item = Item(**data)
    db.add(item)
    db.commit()
    db.refresh(item)
    return _decorate_item(item, 0, set(), True)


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
    if item.owner not in _owner_names(current):
        raise HTTPException(status_code=403, detail="只能修改自己发布的物品")
    if payload.status == "在售" and not payload.image:
        raise HTTPException(status_code=400, detail="发布物品需上传封面图")
    # 该卖家已有其他物品时，校区与已有校区保持一致，避免同卖家跨校区。
    other = (
        db.query(Item)
        .filter(Item.owner.in_(_owner_names(current)), Item.id != item_id)
        .first()
    )
    campus = other.campus if other is not None else payload.campus
    for field, value in payload.model_dump().items():
        if field == "campus":
            setattr(item, field, campus)
        elif field == "images":
            setattr(item, field, json.dumps(value, ensure_ascii=False))
        elif field == "owner":
            continue
        else:
            setattr(item, field, value)
    db.commit()
    db.refresh(item)
    msg_count = db.query(Message).filter(Message.item_id == item_id).count()
    return _decorate_item(item, msg_count, set(), True)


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
    item.message_count = db.query(Message).filter(Message.item_id == item_id).count()
    return _decorate_item(item, item.message_count, {item_id} if liked else set(), True)


@router.patch("/{item_id}/status", response_model=ItemOut)
def set_item_status(
    item_id: int,
    payload: StatusIn,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    if item.owner not in _owner_names(current):
        raise HTTPException(status_code=403, detail="只能修改自己发布的物品")
    item.status = payload.status
    db.commit()
    db.refresh(item)
    msg_count = db.query(Message).filter(Message.item_id == item_id).count()
    return _decorate_item(item, msg_count, set(), True)


@router.delete("/{item_id}", status_code=204)
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
):
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="物品不存在")
    if item.owner not in _owner_names(current) and current.role != "admin":
        raise HTTPException(status_code=403, detail="只能删除自己发布的物品")
    db.query(Message).filter(Message.item_id == item_id).delete()
    db.query(Favorite).filter(Favorite.item_id == item_id).delete()
    db.delete(item)
    db.commit()
