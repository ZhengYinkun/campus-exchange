"""FastAPI 应用入口：创建表、注入种子数据、注册路由、开启跨域。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine, SessionLocal
from app.models.item import Item
from app.models.message import Message
from app.models.user import User  # noqa: F401 确保用户表被建表
from app.routers import items, messages, auth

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
app.include_router(auth.router)


SEED_ITEMS = [
    {"title": "九成新高数教材（上下册）", "description": "大一教材，笔记很少，适合下学期复习", "category": "教材书籍", "price": 18.0, "original_price": 35.0, "campus": "东校区", "condition": "九成新", "owner": "同学A", "contact": "微信 yk-2024", "image": "", "favorite": True, "status": "在售"},
    {"title": "桌面台灯 可调光", "description": "三档色温，充电款，宿舍用刚好", "category": "生活用品", "price": 25.0, "original_price": 40.0, "campus": "西校区", "condition": "八成新", "owner": "同学B", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "机械键盘 87 键 红轴", "description": "自用一年，按键无故障，支持热插拔", "category": "数码电子", "price": 120.0, "original_price": 199.0, "campus": "北校区", "condition": "九成新", "owner": "同学C", "contact": "微信 keyboard-87", "image": "", "favorite": False, "status": "在售"},
    {"title": "健身瑜伽垫", "description": "加厚防滑，宿舍健身用，无破损", "category": "运动户外", "price": 20.0, "original_price": 50.0, "campus": "白云校区", "condition": "八成新", "owner": "同学D", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "自行车 通勤代步", "description": "26 寸，刹车灵敏，离校转出", "category": "交通工具", "price": 150.0, "original_price": 260.0, "campus": "河源校区", "condition": "有磨损", "owner": "同学E", "contact": "电话 138****0000", "image": "", "favorite": False, "status": "在售"},
    {"title": "高等数学辅导习题集", "description": "带课后习题解析，字迹工整", "category": "教材书籍", "price": 12.0, "original_price": 28.0, "campus": "东校区", "condition": "九成新", "owner": "同学F", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "宿舍收纳置物架", "description": "多层铁艺，可放书和杂物，拆装方便", "category": "生活用品", "price": 18.0, "original_price": 36.0, "campus": "东校区", "condition": "八成新", "owner": "同学G", "contact": "微信 shelf-66", "image": "", "favorite": False, "status": "在售"},
    {"title": "蓝牙耳机 半入耳", "description": "续航不错，通话清晰，配充电仓", "category": "数码电子", "price": 65.0, "original_price": 129.0, "campus": "东校区", "condition": "九成新", "owner": "同学H", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "羽毛球拍 入门款", "description": "碳素拍身，含拍套，适合课余打球", "category": "运动户外", "price": 35.0, "original_price": 80.0, "campus": "东校区", "condition": "八成新", "owner": "同学I", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "大学英语四六级词汇书", "description": "高频词标注齐全，适合备考", "category": "教材书籍", "price": 10.0, "original_price": 25.0, "campus": "白云校区", "condition": "九成新", "owner": "同学J", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "床上四件套", "description": "纯棉面料，洗过几次，无破损", "category": "生活用品", "price": 45.0, "original_price": 99.0, "campus": "白云校区", "condition": "八成新", "owner": "同学K", "contact": "微信 bed-22", "image": "", "favorite": False, "status": "在售"},
    {"title": "二手显示器 24 寸", "description": "IPS 屏，接口齐全，办公看剧都合适", "category": "数码电子", "price": 280.0, "original_price": 599.0, "campus": "白云校区", "condition": "九成新", "owner": "同学L", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "跑步运动鞋", "description": "减震舒适，日常慢跑穿，鞋底略有磨损", "category": "运动户外", "price": 60.0, "original_price": 159.0, "campus": "白云校区", "condition": "有磨损", "owner": "同学M", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "马原教材 最新版", "description": "课程用书，笔记较少，卷面干净", "category": "教材书籍", "price": 15.0, "original_price": 32.0, "campus": "河源校区", "condition": "九成新", "owner": "同学N", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "小容量电饭煲", "description": "一人食适用，煮饭煲汤均可，功能正常", "category": "生活用品", "price": 55.0, "original_price": 120.0, "campus": "河源校区", "condition": "八成新", "owner": "同学O", "contact": "微信 rice-88", "image": "", "favorite": False, "status": "在售"},
    {"title": "移动硬盘 500G", "description": "存资料用，读写稳定，配数据线", "category": "数码电子", "price": 90.0, "original_price": 180.0, "campus": "河源校区", "condition": "九成新", "owner": "同学P", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "哑铃一对 可拆装", "description": "包胶哑铃，宿舍健身力量训练用", "category": "运动户外", "price": 40.0, "original_price": 88.0, "campus": "河源校区", "condition": "八成新", "owner": "同学Q", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "考研英语真题集", "description": "历年真题带解析，适合备考同学", "category": "教材书籍", "price": 22.0, "original_price": 45.0, "campus": "河源校区", "condition": "九成新", "owner": "同学R", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "保温杯 500ml", "description": "保温效果好，杯身无磕碰", "category": "生活用品", "price": 15.0, "original_price": 30.0, "campus": "西校区", "condition": "九成新", "owner": "同学S", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
    {"title": "无线鼠标 静音款", "description": "轻量化便携，续航持久，按键安静", "category": "数码电子", "price": 28.0, "original_price": 59.0, "campus": "北校区", "condition": "八成新", "owner": "同学T", "contact": "站内留言", "image": "", "favorite": False, "status": "在售"},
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
