"""认证接口测试：自动注册、登录校验、当前用户与退出。"""


def test_account_auto_register_and_login(client):
    resp = client.post("/api/auth/account", json={"username": "alice", "password": "secret1"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["username"] == "alice"
    assert body["token"]

    again = client.post("/api/auth/account", json={"username": "alice", "password": "secret1"})
    assert again.status_code == 200
    assert again.json()["token"]


def test_wrong_password_rejected(client):
    client.post("/api/auth/account", json={"username": "bob", "password": "right"})
    resp = client.post("/api/auth/account", json={"username": "bob", "password": "wrong"})
    assert resp.status_code == 401


def test_me_with_token(client):
    token = client.post("/api/auth/account", json={"username": "carol", "password": "pw123"}).json()["token"]
    resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["username"] == "carol"


def test_me_without_token_unauthorized(client):
    assert client.get("/api/auth/me").status_code == 401


def test_logout_clears_token(client):
    token = client.post("/api/auth/account", json={"username": "dave", "password": "pw123"}).json()["token"]
    client.post("/api/auth/logout", headers={"Authorization": f"Bearer {token}"})
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401
