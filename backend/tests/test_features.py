"""新增功能测试：分页兜底、浏览历史、管理员鉴权、安全响应头、输入校验。"""


def _login(client, username="testuser", password="pass123"):
    resp = client.post("/api/auth/account", json={"username": username, "password": password})
    assert resp.status_code == 200
    return resp.json()["token"]


def _headers(token):
    return {"Authorization": f"Bearer {token}"}


# ---------- 分页兜底 ----------

def test_pagination_returns_slice_and_total(client):
    resp = client.get("/api/items", params={"page": 1, "page_size": 10})
    assert resp.status_code == 200
    assert len(resp.json()) <= 10
    total = int(resp.headers["X-Total-Count"])
    assert total >= 5
    assert int(resp.headers["X-Total-Count"]) == total


def test_pagination_clamps_invalid_params(client):
    # 非法页码与超上限每页条数应回落默认值，不抛 500。
    resp = client.get("/api/items", params={"page": -3, "page_size": 999})
    assert resp.status_code == 200
    assert int(resp.headers["X-Total-Count"]) >= 5


def test_pagination_second_page(client):
    first = client.get("/api/items", params={"page": 1, "page_size": 5}).json()
    second = client.get("/api/items", params={"page": 2, "page_size": 5}).json()
    first_ids = {i["id"] for i in first}
    second_ids = {i["id"] for i in second}
    assert first_ids.isdisjoint(second_ids)


# ---------- 浏览历史 ----------

def test_browse_history_recorded_and_listed(client):
    token = _login(client, "history_user")
    first = client.get("/api/items").json()[0]
    client.get(f"/api/items/{first['id']}", headers=_headers(token))

    history = client.get("/api/history", headers=_headers(token)).json()
    assert any(i["id"] == first["id"] for i in history)


def test_browse_history_dedup_and_clear(client):
    token = _login(client, "history_dedup")
    item = client.get("/api/items").json()[0]
    client.get(f"/api/items/{item['id']}", headers=_headers(token))
    client.get(f"/api/items/{item['id']}", headers=_headers(token))

    history = client.get("/api/history", headers=_headers(token)).json()
    assert sum(i["id"] == item["id"] for i in history) == 1

    cleared = client.delete("/api/history", headers=_headers(token))
    assert cleared.status_code == 204
    assert client.get("/api/history", headers=_headers(token)).json() == []


def test_history_requires_login(client):
    assert client.get("/api/history").status_code == 401


# ---------- 管理员鉴权 ----------

def test_statistics_forbidden_for_normal_user(client):
    token = _login(client, "normal_user")
    resp = client.get("/api/admin/statistics", headers=_headers(token))
    assert resp.status_code == 403


def test_statistics_ok_for_admin(client):
    token = _login(client, "admin")
    resp = client.get("/api/admin/statistics", headers=_headers(token))
    assert resp.status_code == 200
    body = resp.json()
    assert "overview" in body
    assert "category_distribution" in body
    assert "daily_published" in body
    assert "top_items" in body
    assert len(body["daily_published"]) == 7


def test_statistics_requires_login(client):
    assert client.get("/api/admin/statistics").status_code == 401


# ---------- 安全响应头 ----------

def test_security_headers_present(client):
    resp = client.get("/api/health")
    assert resp.headers["X-Content-Type-Options"] == "nosniff"
    assert resp.headers["X-Frame-Options"] == "SAMEORIGIN"
    assert "Referrer-Policy" in resp.headers
    assert "Permissions-Policy" in resp.headers


# ---------- 输入校验 ----------

def test_invalid_username_rejected(client):
    resp = client.post("/api/auth/account", json={"username": "bad name!", "password": "secret1"})
    assert resp.status_code == 422


def test_blank_message_rejected(client):
    token = _login(client, "blank_user")
    item = client.get("/api/items").json()[0]
    resp = client.post(
        f"/api/messages/{item['id']}",
        json={"content": "   "},
        headers=_headers(token),
    )
    assert resp.status_code == 422


# ---------- 收藏排序 ----------

def test_sort_by_favorite_count(client):
    t1 = _login(client, "fan_a")
    t2 = _login(client, "fan_b")
    items = client.get("/api/items").json()
    a, b = items[0]["id"], items[1]["id"]
    # a 被一人收藏，b 被两人收藏，b 应排在 a 前面。
    client.patch(f"/api/items/{a}/favorite", headers=_headers(t1))
    client.patch(f"/api/items/{b}/favorite", headers=_headers(t1))
    client.patch(f"/api/items/{b}/favorite", headers=_headers(t2))
    order = [i["id"] for i in client.get("/api/items", params={"sort": "likes"}).json()]
    assert order.index(b) < order.index(a)


# ---------- 浏览量短时去重 ----------

def test_views_dedup_within_window(client):
    first = client.get("/api/items").json()[0]
    v1 = client.get(f"/api/items/{first['id']}").json()["views"]
    v2 = client.get(f"/api/items/{first['id']}").json()["views"]
    # 短时间内重复进入，浏览量只计一次。
    assert v2 == v1


# ---------- token 过期校验 ----------

def test_token_expiry_check():
    from datetime import datetime, timedelta, timezone
    from app.deps import _token_expired
    from app.models.user import User

    expired = User(token_expires_at=datetime.now(timezone.utc) - timedelta(minutes=1))
    assert _token_expired(expired) is True
    fresh = User(token_expires_at=datetime.now(timezone.utc) + timedelta(days=1))
    assert _token_expired(fresh) is False
    legacy = User(token_expires_at=None)
    assert _token_expired(legacy) is False
