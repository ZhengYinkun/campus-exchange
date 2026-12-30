"""后台管理接口测试：角色分级鉴权、用户一览、物品管理。"""


def _login(client, username, password="pass123"):
    resp = client.post("/api/auth/account", json={"username": username, "password": password})
    assert resp.status_code == 200
    return resp.json()["token"]


def _headers(token):
    return {"Authorization": f"Bearer {token}"}


def _payload(**overrides):
    payload = {
        "title": "二手台灯",
        "description": "备用",
        "category": "生活用品",
        "price": 15.0,
        "original_price": 30.0,
        "campus": "东校区",
        "condition": "八成新",
        "contact": "留言",
        "image": "/campus-exchange/seed/book.jpg",
        "images": [],
    }
    payload.update(overrides)
    return payload


def test_admin_routes_reject_plain_user(client):
    token = _login(client, "plain_admin_user")
    assert client.get("/api/admin/users", headers=_headers(token)).status_code == 403
    assert client.get("/api/admin/items", headers=_headers(token)).status_code == 403


def test_admin_users_list(client):
    admin = _login(client, "admin")
    _login(client, "listed_user")
    resp = client.get("/api/admin/users", headers=_headers(admin))
    assert resp.status_code == 200
    names = [u["username"] for u in resp.json()]
    assert "listed_user" in names
    assert any(u["role"] == "admin" for u in resp.json())


def test_admin_can_manage_items(client):
    admin = _login(client, "admin")
    user = _login(client, "managed_owner")
    item = client.post("/api/items", json=_payload(), headers=_headers(user)).json()

    off = client.patch(
        f"/api/admin/items/{item['id']}/status",
        json={"status": "已下架"},
        headers=_headers(admin),
    )
    assert off.status_code == 200
    assert off.json()["status"] == "已下架"

    removed = client.delete(f"/api/admin/items/{item['id']}", headers=_headers(admin))
    assert removed.status_code == 204
    assert client.get(f"/api/items/{item['id']}").status_code == 404
