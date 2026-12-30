"""认证接口测试：自动注册、登录校验、当前用户与退出。"""
from datetime import datetime, timedelta, timezone

from app.models.user import User


def test_account_auto_register_and_login(client):
    resp = client.post("/api/auth/account", json={"username": "alice", "password": "secret1"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["username"] == "alice"
    assert body["nickname"] == "alice"
    assert body["token"]

    again = client.post("/api/auth/account", json={"username": "alice", "password": "secret1"})
    assert again.status_code == 200
    assert again.json()["token"]


def test_wrong_password_rejected(client):
    client.post("/api/auth/account", json={"username": "bob", "password": "right1"})
    resp = client.post("/api/auth/account", json={"username": "bob", "password": "wrong1"})
    assert resp.status_code == 401


def test_me_with_token(client):
    token = client.post("/api/auth/account", json={"username": "carol", "password": "pw12345"}).json()["token"]
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["username"] == "carol"
    assert resp.json()["nickname"] == "carol"


def test_update_profile_nickname(client):
    token = client.post("/api/auth/account", json={"username": "nick_user", "password": "pw12345"}).json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    resp = client.patch("/api/auth/profile", json={"nickname": "小陈同学"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["nickname"] == "小陈同学"
    me = client.get("/api/auth/me", headers=headers).json()
    assert me["nickname"] == "小陈同学"


def test_update_profile_password(client):
    token = client.post("/api/auth/account", json={"username": "pw_user", "password": "old1234"}).json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    bad = client.patch(
        "/api/auth/profile",
        json={"old_password": "wrong", "new_password": "new12345"},
        headers=headers,
    )
    assert bad.status_code == 400
    ok = client.patch(
        "/api/auth/profile",
        json={"old_password": "old1234", "new_password": "new12345"},
        headers=headers,
    )
    assert ok.status_code == 200
    relogin = client.post("/api/auth/account", json={"username": "pw_user", "password": "new12345"})
    assert relogin.status_code == 200


def test_update_profile_empty_rejected(client):
    token = client.post("/api/auth/account", json={"username": "empty_user", "password": "pw12345"}).json()["token"]
    resp = client.patch("/api/auth/profile", json={}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 400


def test_me_without_token_unauthorized(client):
    assert client.get("/api/auth/me").status_code == 401


def test_logout_clears_token(client):
    token = client.post("/api/auth/account", json={"username": "dave", "password": "pw12345"}).json()["token"]
    client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_expired_token_treated_anonymous(client, db):
    token = client.post(
        "/api/auth/account", json={"username": "exp_user", "password": "pass123"}
    ).json()["token"]
    user = db.query(User).filter(User.username == "exp_user").first()
    user.token_expires_at = datetime.now(timezone.utc) - timedelta(days=1)
    db.commit()

    headers = {"Authorization": f"Bearer {token}"}
    # 只读列表不报错，且过期 token 不被视为已登录：收藏列表为空。
    fav = client.get("/api/items", params={"favorite": "true"}, headers=headers)
    assert fav.status_code == 200
    assert fav.json() == []
    # 受保护接口按未登录处理。
    assert client.get("/api/auth/me", headers=headers).status_code == 401
