"""测试公共夹具：使用独立内存库，避免污染开发数据库。"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import app.models.item  # noqa: F401  确保模型已注册到 Base.metadata
import app.models.message  # noqa: F401
import app.models.favorite  # noqa: F401
import app.models.user  # noqa: F401
from app.database import Base, get_db
from app.main import app, SEED_ITEMS
from app.models.item import Item


@pytest.fixture()
def client():
    # 单连接内存库：表结构与数据在所有会话间共享
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=__import__("sqlalchemy.pool", fromlist=["StaticPool"]).StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    session = TestingSession()
    for row in SEED_ITEMS:
        session.add(Item(**row))
    session.commit()
    session.close()

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
    app.dependency_overrides.clear()
