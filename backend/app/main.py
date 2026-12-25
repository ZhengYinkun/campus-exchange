"""FastAPI 应用入口：创建表、注入种子数据、注册路由、开启跨域。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine, SessionLocal
from app.models.item import Item
from app.models.message import Message
from app.routers import items, messages

app = FastAPI(title="校园二手物品交换平台", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(items.router)
app.include_router(messages.router)


SEED_ITEMS = [
    {"title": "九成新高数教材（上下册）", "description": "大一教材，笔记很少，适合下学期复习", "category": "教材书籍", "price": 18.0, "original_price": 35.0, "campus": "东校区", "condition": "九成新", "owner": "同学A", "contact": "微信 yk-2024", "image": "", "favorite": True, "status": "在售"},
    {"title": "桌面台灯 可调光", "description": "三档色温，充电款，宿舍用刚好", "category": "生活用品", "price": 25.0, "original_price": 40.0, "campus": "西校区", "condition": "八成新", "owner": "同学B", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "机械键盘 87 键 红轴", "description": "自用一年，按键无故障，支持热插拔", "category": "数码电子", "price": 120.0, "original_price": 199.0, "campus": "北校区", "condition": "九成新", "owner": "同学C", "contact": "微信 keyboard-87", "image": "", "favorite": False, "status": "在售"},
    {"title": "健身瑜伽垫", "description": "加厚防滑，宿舍健身用，无破损", "category": "运动户外", "price": 20.0, "original_price": 50.0, "campus": "白云校区", "condition": "八成新", "owner": "同学D", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "自行车 通勤代步", "description": "26 寸，刹车灵敏，离校转出", "category": "交通工具", "price": 150.0, "original_price": 260.0, "campus": "河源校区", "condition": "有磨损", "owner": "同学E", "contact": "电话 138****0000", "image": "", "favorite": False, "status": "在售"},
]


def seed_data():
    """表为空时写入示例物品，便于演示和测试页面展示。"""
    db = SessionLocal()
    if db.query(Item).count() == 0:
        for row in SEED_ITEMS:
            db.add(Item(**row))
        db.commit()
    db.close()


def init_db():
    Base.metadata.create_all(bind=engine)
    seed_data()


# 模块导入时即建表，兼容直接运行与部署平台启动
init_db()


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "campus-exchange"}
