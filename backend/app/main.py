"""FastAPI 应用入口：创建表、注入种子数据、注册路由、开启跨域。"""
import json
import os
import random
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.database import Base, engine, SessionLocal
from app.middleware import SecurityHeadersMiddleware
from app.models.item import Item
from app.models.message import Message
from app.models.favorite import Favorite  # noqa: F401 确保收藏表被建表
from app.models.history import BrowseHistory  # noqa: F401 确保浏览历史表被建表
from app.models.user import User  # noqa: F401 确保用户表被建表
from app.models.favorite import Favorite  # noqa: F401 确保收藏表被建表
from app.models.report import Report  # noqa: F401 确保举报表被建表
from app.models.audit import AuditLog  # noqa: F401 确保审计表被建表
from app.security import hash_password, new_salt
from app.routers import items, messages, auth, history, admin, reports, users

# 允许跨域的来源：本地开发与线上站点作为默认值，环境变量按逗号分隔补充。
_DEFAULT_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://zhengyinkun.github.io",
]
_EXTRA_ORIGINS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "").split(",")
    if o.strip()
]
CORS_ORIGINS = _DEFAULT_ORIGINS + [o for o in _EXTRA_ORIGINS if o not in _DEFAULT_ORIGINS]

app = FastAPI(title="校园二手物品交换平台", version="1.0.0")

app.add_middleware(SecurityHeadersMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def unhandled_exception(request: Request, exc: Exception):
    """兜底未捕获异常，统一返回一致的 JSON 错误格式，避免栈信息外泄。"""
    return JSONResponse(status_code=500, content={"detail": "服务器内部错误"})

app.include_router(items.router)
app.include_router(messages.router)
app.include_router(auth.router)
app.include_router(history.router)
app.include_router(admin.router)
app.include_router(reports.router)
app.include_router(users.router)


NICKNAMES = [
    "小橙子", "阿泽", "爱运动的猫", "会飞的鱼", "自习室常客", "奔跑的蜗牛",
    "安静的晚风", "阳光少年", "橘子汽水", "月亮邮递员", "星星点灯", "咸鱼翻身",
    "奶茶三分糖", "篮球爱好者", "羽毛球搭子", "番茄炒蛋", "土豆马铃薯", "面包超人",
    "单车少年", "草莓熊", "快乐小狗", "打工人", "晚自习后", "桂花香", "南风知意",
    "晴天小猪", "半糖去冰", "一只飞鸟", "山野清风", "隔壁桌同学", "追光者",
    "懒人一枚", "熬夜冠军", "早起飞鸟", "林间小鹿", "周末宅家", "耳机分你一半",
    "口袋妖怪", "快乐源泉", "白熊咖啡",
]

CAMPUSES = ["东校区", "西校区", "北校区", "白云校区", "河源校区"]
CONDITIONS = ["全新", "九成新", "八成新", "有磨损"]

IMAGE_BASE = "/campus-exchange/"

# 封面关键词映射：未命中关键词的物品不展示封面。
COVER_IMAGE_MAP = [
    ("台灯", "seed/lamp.jpg"),
    ("保温杯", "seed/cup.jpg"),
    ("键盘", "seed/keyboard.jpg"),
    ("耳机", "seed/headphone.jpg"),
    ("显示器", "seed/monitor.jpg"),
    ("鼠标", "seed/mouse.jpg"),
    ("音箱", "seed/speaker.jpg"),
    ("充电宝", "seed/powerbank.jpg"),
    ("哑铃", "seed/dumbbell.jpg"),
    ("篮球", "seed/basketball.jpg"),
    ("头盔", "seed/helmet.jpg"),
    ("羽毛球拍", "seed/racket.jpg"),
    ("通勤代步", "seed/bike.jpg"),
    ("拖鞋", "seed/slipper.jpg"),
    ("风扇", "seed/fan.jpg"),
    ("收纳", "seed/shelf.jpg"),
    ("洗衣液", "seed/laundry.jpg"),
    ("晾衣架", "seed/hanger.jpg"),
    ("数据线", "seed/charger.jpg"),
    ("充电器", "seed/charger.jpg"),
    ("硬盘", "seed/harddisk.jpg"),
    ("护膝", "seed/knee.jpg"),
    ("跳绳", "seed/rope.jpg"),
    ("弹力带", "seed/band.jpg"),
    ("背包", "seed/backpack.jpg"),
    ("乒乓球", "seed/pingpong.jpg"),
    ("运动鞋", "seed/shoe.jpg"),
    ("后视镜", "seed/mirror.jpg"),
    ("密码锁", "seed/lock.jpg"),
    ("车锁", "seed/lock.jpg"),
]

MESSAGE_CONTENTS = [
    "还在吗？物品还出不出",
    "可以小刀吗，能便宜一点吗",
    "是哪个校区的，方便面交吗",
    "成色和描述一致吗，能看实拍图吗",
    "配件都齐全吗，还在保修期吗",
    "什么时候可以交易，周末有空吗",
    "能留到我周末回学校吗",
    "学生价能不能再优惠一点",
    "和图片上一样吗，有没有明显瑕疵",
    "已经出掉了吗，我可以自提",
]

CATEGORY_TEMPLATES = {
    "教材书籍": {
        "titles": [
            "《高等数学》教材（上下册）", "大学英语四六级词汇书", "马原教材 最新版",
            "高等数学辅导习题集", "考研英语历年真题集", "线性代数讲义",
            "概率论与数理统计教材", "Python 程序设计教程", "数据结构辅导用书",
            "计算机组成原理笔记", "大学物理教材", "经济学基础课本",
        ],
        "descs": [
            "上下册齐全，笔记很少，卷面干净，适合下学期复习",
            "单词按单元编排，带例句，备考四级六级都适用",
            "最新版教材，内页完好，重点段落有少量划线",
            "习题配详解，题型覆盖期末常考范围",
            "真题按年份装订，解析完整，适合备考刷阅读",
            "带课后习题解析，重点公式已标注，期末复习可直接带走",
            "课程用书，公式推导完整，无缺页破损",
            "配代码示例，内页整洁，适合入门自学",
            "题型分类整理，附思路解析，复习备考可用",
            "手写笔记重点齐全，条理清晰，配合课本复习",
            "课程用书，笔记很少，课后习题部分已作答",
            "内页完好，只有少量划线，概念讲解通俗易懂",
        ],
        "price": (8, 35),
    },
    "生活用品": {
        "titles": [
            "桌面台灯 可调光", "宿舍收纳置物架", "床上四件套", "小容量电饭煲",
            "保温杯 500ml", "宿舍风扇 静音款", "穿衣镜 全身镜", "晾衣架 折叠款",
            "桌面收纳盒", "洗衣液囤货装", "宿舍拖鞋 防滑", "毛巾浴巾套装",
        ],
        "descs": [
            "三档调光，插电使用，宿舍桌面照明刚好",
            "多层铁艺，拆装方便，放书和杂物都合适",
            "洗过几次，面料柔软，搬家转出，无明显破损",
            "一人食容量，煮饭正常，内胆无明显划痕",
            "500ml 容量，保温效果好，杯身有少量使用痕迹",
            "桌面小风扇，风力柔和，运转噪音小",
            "落地全身镜，边框完好，成像清晰无变形",
            "可折叠收纳，阳台晾晒衣物被子都合适",
            "分层收纳文具和杂物，整理桌面用，成色如图",
            "囤多了转出，香味清淡，日常衣物清洗适用",
            "浴室防滑底，穿洗过几次，尺码标准",
            "毛巾浴巾一套，洗净晾干，搬家闲置转出",
        ],
        "price": (12, 60),
    },
    "数码电子": {
        "titles": [
            "机械键盘 87 键 红轴", "蓝牙耳机 半入耳", "二手显示器 24 寸",
            "移动硬盘 500G", "无线鼠标 静音款", "便携蓝牙音箱", "USB 扩展坞",
            "充电器与数据线套装", "电脑散热器", "二手充电宝 20000mAh",
            "手写板 入门款", "摄像头 高清款",
        ],
        "descs": [
            "87 键红轴，按键无故障，配连接线，手感安静",
            "半入耳佩戴稳固，通话清晰，配充电仓",
            "24 寸 IPS 屏，接口齐全，办公看剧都合适",
            "500G 存资料用，读写稳定，数据线一并给",
            "静音按键，手感轻便，接收器一并附赠",
            "蓝牙连接稳定，音量够用，随身便携",
            "多接口扩展，接鼠标键盘 U 盘都正常",
            "充电头加数据线套装，接口通用，功能完好",
            "笔记本散热底座，风力可调，垫高支架两用",
            "20000mAh 大容量，续航持久，带充电线",
            "入门绘图板，压感正常，配笔，适合网课写字",
            "高清画质，带麦克风，视频会议上课适用",
        ],
        "price": (25, 300),
    },
    "运动户外": {
        "titles": [
            "健身瑜伽垫", "羽毛球拍 入门款", "跑步运动鞋", "哑铃一对 可拆装",
            "跳绳 计数款", "篮球 7 号", "骑行头盔", "护膝护肘套装",
            "运动水壶", "瑜伽弹力带", "乒乓球拍一对", "登山背包",
        ],
        "descs": [
            "加厚防滑，垫面回弹好，宿舍做拉伸健身用",
            "碳素拍身重量轻，含拍套，课余打球适用",
            "减震鞋底，日常慢跑穿，鞋底略有磨损",
            "包胶哑铃可拆装调重量，宿舍力量训练用",
            "带计数器，轴承顺滑，跳绳健身不打卷",
            "7 号标准球，表皮防滑，课余打球用",
            "骑行护具，内衬透气，上路骑行佩戴安全",
            "护膝护肘一对，弹性贴合，运动防护用",
            "大容量水壶，防漏密封，跑步健身携带方便",
            "拉力带多档位，练腿拉伸都适用，收纳方便",
            "双拍配球，胶皮平整，课余对打适用",
            "多隔层收纳，背负透气，短途出行徒步合适",
        ],
        "price": (15, 80),
    },
    "交通工具": {
        "titles": [
            "自行车 通勤代步", "电动车后座配件", "头盔 安全款",
            "自行车锁 密码锁", "骑行手套", "电动车充电器",
            "自行车车筐", "防滑车胎", "后视镜一对", "电动车脚撑",
            "自行车挡泥板", "便携打气筒",
        ],
        "descs": [
            "26 寸通勤车，刹车灵敏，离校转出",
            "后座软垫，尺寸通用，加装载人用",
            "骑行安全头盔，内衬完好，骑车佩戴防护",
            "五位密码钢缆锁，防盗停车，免带钥匙",
            "防滑减震，握把舒适，长途骑行适用",
            "原装充电器，接口匹配，充电正常",
            "前车筐，铁丝牢固，放包和杂物方便",
            "防滑耐磨车胎，抓地稳，更换备用",
            "车把后视镜一对，视野清晰，镜面完好",
            "侧脚撑，支撑稳固，停车立车适用",
            "前后挡泥板，防泥水飞溅，雨天骑行用",
            "便携打气筒，气压表正常，随车备用",
        ],
        "price": (10, 180),
    },
}

CONTACTS = ["站内留言", "站内留言", "站内留言", "微信 yk-2024", "微信 shelf-66", "微信 rice-88", "电话 138****0000"]

# 校区配额：白云校区最多，其次河源、东校区，西、北校区最少。
# 示范账号另发三件东校区物品，配额为其余种子物品的分布。
CAMPUS_QUOTA = {
    "白云校区": 25,
    "河源校区": 21,
    "东校区": 17,
    "西校区": 16,
    "北校区": 16,
}

# 图集组：封面与详情图为同一件物品的多角度实拍，已下载到本地打包。
IMAGE_GROUPS: dict[str, dict] = {
    "lamp":      {"cover": "seed/lamp.jpg",      "detail": ["seed/detail/lamp-d1.jpg"]},
    "keyboard":  {"cover": "seed/keyboard.jpg",  "detail": ["seed/detail/keyboard-d1.jpg"]},
    "headphone": {"cover": "seed/headphone.jpg", "detail": ["seed/detail/headphone-d1.jpg"]},
    "mouse":     {"cover": "seed/mouse.jpg",     "detail": ["seed/detail/mouse-d1.jpg"]},
    "powerbank": {"cover": "seed/powerbank.jpg", "detail": ["seed/detail/powerbank-d1.jpg"]},
    "dumbbell":  {"cover": "seed/dumbbell.jpg",  "detail": ["seed/detail/dumbbell-d1.jpg"]},
    "helmet":    {"cover": "seed/helmet.jpg",    "detail": ["seed/detail/helmet-d1.jpg"]},
    "shelf":     {"cover": "seed/shelf.jpg",     "detail": ["seed/detail/shelf-d1.jpg"]},
    "backpack":  {"cover": "seed/backpack.jpg",  "detail": ["seed/detail/backpack-d1.jpg"]},
    "shoe":      {"cover": "seed/shoe.jpg",      "detail": ["seed/detail/shoe-d1.jpg"]},
    "cup":       {"cover": "seed/cup.jpg",       "detail": ["seed/detail/cup-d1.jpg"]},
    "laundry":   {"cover": "seed/laundry.jpg",   "detail": ["seed/detail/laundry-d1.jpg"]},
    "charger":   {"cover": "seed/charger.jpg",   "detail": ["seed/detail/charger-d1.jpg"]},
    "lock":      {"cover": "seed/lock.jpg",      "detail": ["seed/detail/lock-d1.jpg"]},
    "band":      {"cover": "seed/band.jpg",      "detail": ["seed/detail/band-d1.jpg"]},
    "hanger":    {"cover": "seed/hanger.jpg",    "detail": ["seed/detail/hanger-d1.jpg"]},
    "mirror":    {"cover": "seed/mirror.jpg",    "detail": ["seed/detail/mirror-d1.jpg"]},
    "slipper":   {"cover": "seed/slipper.jpg",   "detail": ["seed/detail/slipper-d1.jpg"]},
    "fan":       {"cover": "seed/fan.jpg",       "detail": ["seed/detail/fan-d1.jpg"]},
}

# 标题关键词 -> 图集组键；命中后封面与详情图取自同一组，避免张冠李戴。
TITLE_GROUP_MAP = [
    ("台灯", "lamp"), ("保温杯", "cup"), ("键盘", "keyboard"), ("耳机", "headphone"),
    ("鼠标", "mouse"), ("充电宝", "powerbank"), ("哑铃", "dumbbell"), ("头盔", "helmet"),
    ("收纳", "shelf"), ("背包", "backpack"), ("运动鞋", "shoe"), ("洗衣液", "laundry"),
    ("数据线", "charger"), ("充电器", "charger"), ("密码锁", "lock"), ("车锁", "lock"),
    ("弹力带", "band"), ("晾衣架", "hanger"), ("穿衣镜", "mirror"), ("全身镜", "mirror"),
    ("拖鞋", "slipper"), ("风扇", "fan"),
]


def _group_for(category: str, title: str) -> Optional[dict]:
    if category == "教材书籍":
        return None
    for keyword, group_key in TITLE_GROUP_MAP:
        if keyword in title:
            return IMAGE_GROUPS.get(group_key)
    return None


def _cover_for(category: str, title: str, rng: random.Random) -> str:
    """封面图：约四分之一物品不上传封面，其余按关键词匹配同品类实拍图。"""
    if rng.random() < 0.25:
        return ""
    if category == "教材书籍":
        return IMAGE_BASE + "seed/book.jpg"
    for keyword, filename in COVER_IMAGE_MAP:
        if keyword in title:
            return IMAGE_BASE + filename
    return ""


def _detail_images(group: Optional[dict]) -> list[str]:
    """详情图：同物品多角度；没有图集的物品只保留封面，不补别的品类图片。"""
    if not group:
        return []
    return [IMAGE_BASE + path for path in group["detail"]]


def build_seed_items(count: int = 95):
    """生成示例物品：固定随机种子，卖家昵称、浏览量、图片数量随机但可复现。"""
    rng = random.Random(20261227)
    items = []
    categories = list(CATEGORY_TEMPLATES.keys())
    # 按配额构造校区序列并打乱，保证整体校区数量满足配额。
    campus_pool: list[str] = []
    for campus, quota in CAMPUS_QUOTA.items():
        campus_pool.extend([campus] * quota)
    rng.shuffle(campus_pool)
    # 卖家按配额划入各校区，同卖家物品始终在同一校区，计数严格贴合配额。
    owner_plan = (
        ["白云校区"] * 11 + ["河源校区"] * 9 + ["东校区"] * 8
        + ["西校区"] * 6 + ["北校区"] * 6
    )
    rng.shuffle(owner_plan)
    campus_owners: dict[str, list[str]] = {c: [] for c in CAMPUS_QUOTA}
    for name, campus in zip(NICKNAMES, owner_plan):
        campus_owners[campus].append(name)
    now = datetime.now(timezone.utc)
    for i in range(count):
        category = categories[i % len(categories)]
        tpl = CATEGORY_TEMPLATES[category]
        pair_idx = i % len(tpl["titles"])
        title = tpl["titles"][pair_idx]
        desc = tpl["descs"][pair_idx]
        low, high = tpl["price"]
        original = rng.randint(low, high)
        price = round(original * rng.uniform(0.3, 0.75))
        campus = campus_pool[i]
        owner = rng.choice(campus_owners[campus])
        group = _group_for(category, title)
        if group:
            image = IMAGE_BASE + group["cover"]
            detail = _detail_images(group)
        else:
            image = _cover_for(category, title, rng)
            detail = []
        created_at = now - timedelta(days=rng.randint(0, 30), hours=rng.randint(0, 23))
        items.append({
            "title": title,
            "description": desc,
            "category": category,
            "price": price,
            "original_price": original,
            "campus": campus,
            "condition": rng.choice(CONDITIONS),
            "owner": owner,
            "contact": rng.choice(CONTACTS),
            "image": image,
            "images": json.dumps(detail, ensure_ascii=False),
            "views": rng.randint(0, 280),
            "status": "在售",
            "created_at": created_at,
        })
    return items


SEED_ITEMS = build_seed_items()


DEMO_USERNAME = "demo"
DEMO_NICKNAME = "示范同学"
DEMO_PASSWORD = "demo12345"

DEMO_ITEMS = [
    {
        "title": "机械键盘 87 键 红轴",
        "description": "自用一年，按键无故障，配件齐全，红轴手感适合宿舍安静使用。",
        "category": "数码电子", "price": 120, "original_price": 260,
        "campus": "东校区", "condition": "九成新", "contact": "微信 demo-2024",
        "image": IMAGE_BASE + "seed/keyboard.jpg",
        "images": json.dumps([IMAGE_BASE + "seed/detail/keyboard-d1.jpg"], ensure_ascii=False),
        "status": "在售",
    },
    {
        "title": "线性代数讲义",
        "description": "带课后习题解析，重点公式已标注，期末复习可以直接带走。",
        "category": "教材书籍", "price": 10, "original_price": 28,
        "campus": "东校区", "condition": "九成新", "contact": "微信 demo-2024",
        "image": IMAGE_BASE + "seed/book.jpg",
        "images": json.dumps([], ensure_ascii=False),
        "status": "在售",
    },
    {
        "title": "登山背包",
        "description": "多隔层收纳，背负透气，短途出行徒步合适，无破损。",
        "category": "运动户外", "price": 35, "original_price": 70,
        "campus": "东校区", "condition": "八成新", "contact": "微信 demo-2024",
        "image": IMAGE_BASE + "seed/backpack.jpg",
        "images": json.dumps([IMAGE_BASE + "seed/detail/backpack-d1.jpg"], ensure_ascii=False),
        "status": "在售",
    },
    {
        "title": "桌面收纳盒（草稿）",
        "description": "整理桌面用，分层放文具和杂物，搬家准备转出，先存个草稿。",
        "category": "生活用品", "price": 8, "original_price": 18,
        "campus": "东校区", "condition": "八成新", "contact": "站内留言",
        "image": IMAGE_BASE + "seed/shelf.jpg",
        "images": json.dumps([], ensure_ascii=False),
        "status": "草稿",
    },
]

# 已售出物品：供示范同学收藏展示“已售出”卡片效果，不计入在架统计。
SOLD_ITEMS = [
    {
        "title": "蓝牙耳机 半入耳",
        "description": "续航不错，通话清晰，配充电仓，已经出给同学了。",
        "category": "数码电子", "price": 45, "original_price": 120,
        "campus": "白云校区", "condition": "九成新", "owner": "橘子汽水",
        "contact": "站内留言", "image": IMAGE_BASE + "seed/headphone.jpg",
        "images": json.dumps([IMAGE_BASE + "seed/detail/headphone-d1.jpg"], ensure_ascii=False),
        "status": "已售出",
    },
    {
        "title": "桌面台灯 可调光",
        "description": "宿舍用刚好，功能正常，无破损，已被室友拍下。",
        "category": "生活用品", "price": 18, "original_price": 40,
        "campus": "河源校区", "condition": "八成新", "owner": "月亮邮递员",
        "contact": "站内留言", "image": IMAGE_BASE + "seed/lamp.jpg",
        "images": json.dumps([IMAGE_BASE + "seed/detail/lamp-d1.jpg"], ensure_ascii=False),
        "status": "已售出",
    },
    {
        "title": "篮球 7 号",
        "description": "7 号标准球，表皮防滑，课余打球用，已经出掉了。",
        "category": "运动户外", "price": 25, "original_price": 55,
        "campus": "东校区", "condition": "八成新", "owner": "篮球爱好者",
        "contact": "站内留言", "image": IMAGE_BASE + "seed/basketball.jpg",
        "images": json.dumps([], ensure_ascii=False),
        "status": "已售出",
    },
    {
        "title": "无线鼠标 静音款",
        "description": "静音按键，手感轻便，接收器一并附赠，已售出。",
        "category": "数码电子", "price": 20, "original_price": 50,
        "campus": "北校区", "condition": "九成新", "owner": "安静的晚风",
        "contact": "站内留言", "image": IMAGE_BASE + "seed/mouse.jpg",
        "images": json.dumps([IMAGE_BASE + "seed/detail/mouse-d1.jpg"], ensure_ascii=False),
        "status": "已售出",
    },
]


def seed_demo(db: SessionLocal, items: list[Item]) -> None:
    """写入示范用户及其发布、收藏、留言与草稿，便于直接展示主页各模块。"""
    demo = db.query(User).filter(User.username == DEMO_USERNAME).first()
    if demo is None:
        salt = new_salt()
        demo = User(
            username=DEMO_USERNAME,
            nickname=DEMO_NICKNAME,
            salt=salt,
            password_hash=hash_password(DEMO_PASSWORD, salt),
            role="user",
            show_favorites=True,
            show_messages=True,
        )
        db.add(demo)
        db.flush()

        now = datetime.now(timezone.utc)
        demo_items = []
        for idx, row in enumerate(DEMO_ITEMS):
            item = Item(
                **row,
                owner=DEMO_NICKNAME,
                views=random.Random(idx).randint(20, 120),
                created_at=now - timedelta(days=idx, hours=idx),
            )
            db.add(item)
            demo_items.append(item)
        db.flush()

        # 收藏若干在售物品与几条已售出物品，用于展示收藏模块和已售卡片效果。
        on_sale = [it for it in items if it.status == "在售"]
        sold = [it for it in items if it.status == "已售出"]
        fav_targets = on_sale[:3] + sold[:2]
        for target in fav_targets:
            db.add(Favorite(user_id=demo.id, item_id=target.id))

        # 示范用户对外发出的留言，用于展示留言模块。
        for idx, target in enumerate(on_sale[:2]):
            db.add(Message(
                item_id=target.id,
                user_id=demo.id,
                sender=DEMO_NICKNAME,
                content=MESSAGE_CONTENTS[idx],
                created_at=now - timedelta(days=idx + 1),
            ))

        # 收到的留言：其他同学在示范同学发布的物品下咨询。
        received = [
            (demo_items[0], "篮球爱好者", MESSAGE_CONTENTS[2], 2),
            (demo_items[0], "自习室常客", MESSAGE_CONTENTS[5], 1),
            (demo_items[1], "橘子汽水", MESSAGE_CONTENTS[0], 1),
        ]
        for target, sender, content, days in received:
            db.add(Message(
                item_id=target.id,
                user_id=None,
                sender=sender,
                content=content,
                created_at=now - timedelta(days=days),
            ))
        db.flush()


def seed_data():
    """表为空时写入示例物品与模拟留言，便于演示和测试页面展示。"""
    db = SessionLocal()
    if db.query(Item).count() == 0:
        items = []
        for row in SEED_ITEMS + SOLD_ITEMS:
            item = Item(**row)
            db.add(item)
            items.append(item)
        db.flush()

        msg_rng = random.Random(20261227)
        for item in items:
            views = item.views or 0
            # 浏览热度越高，咨询留言越多；少量随机抖动，避免数量完全一致。
            count = max(0, round(views / 35)) + msg_rng.randint(0, 1)
            for _ in range(count):
                created_at = item.created_at + timedelta(
                    minutes=msg_rng.randint(0, 60 * 24 * 20)
                )
                db.add(
                    Message(
                        item_id=item.id,
                        sender=msg_rng.choice(NICKNAMES),
                        content=msg_rng.choice(MESSAGE_CONTENTS),
                        created_at=created_at,
                    )
                )
        seed_demo(db, items)
        db.commit()
    else:
        seed_demo(db, db.query(Item).filter(Item.status == "在售").all())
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
