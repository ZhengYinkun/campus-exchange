"""数据库连接与会话管理。

使用 SQLite 作为本地数据库，免安装外部数据库服务；
通过环境变量 DATABASE_URL 可在部署时替换为其他数据库。
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./campus_exchange.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


def get_db():
    """FastAPI 依赖注入：每个请求独立一个数据库会话，结束后关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
