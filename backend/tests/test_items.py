"""物品接口测试：列表、搜索、详情、增改删、收藏、排序筛选与登录鉴权。"""


def _login(client, username="testuser", password="pass123"):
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


def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_list_items(client):
    resp = client.get("/api/items")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) >= 5


def test_search_keyword(client):
    resp = client.get("/api/items", params={"keyword": "教材"})
    assert resp.status_code == 200
    titles = [item["title"] for item in resp.json()]
    assert any("教材" in t for t in titles)


def test_filter_category(client):
    resp = client.get("/api/items", params={"category": "数码电子"})
    assert resp.status_code == 200
    assert all(item["category"] == "数码电子" for item in resp.json())


def test_filter_category_and_campus(client):
    resp = client.get("/api/items", params={"category": "交通工具", "campus": "河源校区"})
    assert resp.status_code == 200
    data = resp.json()
    assert all(item["category"] == "交通工具" for item in data)
    assert all(item["campus"] == "河源校区" for item in data)


def test_get_item_detail_increases_views(client):
    first = client.get("/api/items").json()[0]
    client.get(f"/api/items/{first['id']}")
    second = client.get(f"/api/items/{first['id']}").json()
    assert second["views"] >= 2


def test_item_not_found(client):
    resp = client.get("/api/items/9999")
    assert resp.status_code == 404


def test_create_requires_login(client):
    resp = client.post("/api/items", json=_payload())
    assert resp.status_code == 401


def test_create_item(client):
    token = _login(client)
    resp = client.post("/api/items", json=_payload(), headers=_headers(token))
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] > 0
    assert body["status"] == "在售"
    assert body["owner"] == "testuser"


def test_create_item_validation(client):
    token = _login(client)
    resp = client.post("/api/items", json={"title": "", "category": "", "price": -1}, headers=_headers(token))
    assert resp.status_code == 422


def test_update_own_item(client):
    token = _login(client)
    created = client.post("/api/items", json=_payload(), headers=_headers(token)).json()
    resp = client.put(
        f"/api/items/{created['id']}",
        json=_payload(title="改名后的物品", description="已更新"),
        headers=_headers(token),
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "改名后的物品"


def test_create_reuses_owner_campus(client):
    token = _login(client, "campus_user", "pass123")
    first = client.post("/api/items", json=_payload(campus="东校区"), headers=_headers(token)).json()
    second = client.post("/api/items", json=_payload(campus="西校区"), headers=_headers(token)).json()
    assert first["campus"] == "东校区"
    assert second["campus"] == "东校区"


def test_update_keeps_owner_campus(client):
    token = _login(client, "campus_user2", "pass123")
    first = client.post("/api/items", json=_payload(campus="北校区"), headers=_headers(token)).json()
    client.post("/api/items", json=_payload(title="第二件"), headers=_headers(token))
    resp = client.put(
        f"/api/items/{first['id']}",
        json=_payload(campus="白云校区"),
        headers=_headers(token),
    )
    assert resp.status_code == 200
    assert resp.json()["campus"] == "北校区"


def test_update_other_item_forbidden(client):
    owner = _login(client, "owner_a", "pass123")
    other = _login(client, "owner_b", "pass123")
    created = client.post("/api/items", json=_payload(), headers=_headers(owner)).json()
    resp = client.put(f"/api/items/{created['id']}", json=_payload(), headers=_headers(other))
    assert resp.status_code == 403


def test_toggle_favorite_requires_login(client):
    first = client.get("/api/items").json()[0]
    resp = client.patch(f"/api/items/{first['id']}/favorite")
    assert resp.status_code == 401


def test_toggle_favorite(client):
    token = _login(client, "fan_user", "pass123")
    first = client.get("/api/items").json()[0]
    resp = client.patch(f"/api/items/{first['id']}/favorite", headers=_headers(token))
    assert resp.status_code == 200
    assert resp.json()["favorite"] is True
    again = client.patch(f"/api/items/{first['id']}/favorite", headers=_headers(token))
    assert again.json()["favorite"] is False


def test_delete_own_item(client):
    token = _login(client)
    created = client.post("/api/items", json=_payload(), headers=_headers(token)).json()
    resp = client.delete(f"/api/items/{created['id']}", headers=_headers(token))
    assert resp.status_code == 204
    assert client.get(f"/api/items/{created['id']}").status_code == 404


def test_delete_other_item_forbidden(client):
    owner = _login(client, "owner_c", "pass123")
    other = _login(client, "owner_d", "pass123")
    created = client.post("/api/items", json=_payload(), headers=_headers(owner)).json()
    resp = client.delete(f"/api/items/{created['id']}", headers=_headers(other))
    assert resp.status_code == 403


def test_delete_item_with_messages(client):
    token = _login(client)
    item = client.post("/api/items", json=_payload(title="临时待删物品"), headers=_headers(token)).json()
    client.post(f"/api/messages/{item['id']}", json={"content": "还在吗"}, headers=_headers(token))
    resp = client.delete(f"/api/items/{item['id']}", headers=_headers(token))
    assert resp.status_code == 204
    assert client.get(f"/api/items/{item['id']}").status_code == 404
    assert client.get(f"/api/messages/{item['id']}").json() == []


def test_sort_price_desc_and_asc(client):
    desc = client.get("/api/items", params={"sort": "price_desc"}).json()
    asc = client.get("/api/items", params={"sort": "price_asc"}).json()
    prices_desc = [i["price"] for i in desc]
    prices_asc = [i["price"] for i in asc]
    assert prices_desc == sorted(prices_desc, reverse=True)
    assert prices_asc == sorted(prices_asc)


def test_price_range_filter(client):
    resp = client.get("/api/items", params={"min_price": 100, "max_price": 200})
    data = resp.json()
    assert all(100 <= i["price"] <= 200 for i in data)


def test_filter_by_owner(client):
    token = _login(client, "mine", "pass123")
    client.post("/api/items", json=_payload(title="我的第一件"), headers=_headers(token))
    resp = client.get("/api/items", params={"owner": "mine"})
    assert resp.status_code == 200
    assert all(i["owner"] == "mine" for i in resp.json())
    assert len(resp.json()) == 1


def test_filter_favorites_by_current_user(client):
    # 未登录时我的收藏为空
    assert client.get("/api/items", params={"favorite": "true"}).json() == []

    token = _login(client, "fav_owner", "pass123")
    first = client.get("/api/items").json()[0]
    client.patch(f"/api/items/{first['id']}/favorite", headers=_headers(token))

    data = client.get("/api/items", params={"favorite": "true"}, headers=_headers(token)).json()
    assert len(data) == 1
    assert data[0]["id"] == first["id"]
    assert all(i["favorite"] is True for i in data)

    # 另一个用户看不到前一个用户的收藏
    other = _login(client, "other_user", "pass123")
    other_data = client.get("/api/items", params={"favorite": "true"}, headers=_headers(other)).json()
    assert other_data == []


def test_message_count_reflected(client):
    token = _login(client, "msg_user")
    first = client.get("/api/items").json()[0]
    before = client.get(f"/api/items/{first['id']}").json()["message_count"]
    client.post(
        f"/api/messages/{first['id']}",
        json={"content": "想问下"},
        headers=_headers(token),
    )
    after = client.get(f"/api/items/{first['id']}").json()["message_count"]
    assert after == before + 1


def test_item_status_flow(client):
    token = _login(client, "status_owner", "pass123")
    created = client.post("/api/items", json=_payload(), headers=_headers(token)).json()

    off = client.patch(
        f"/api/items/{created['id']}/status",
        json={"status": "已下架"},
        headers=_headers(token),
    )
    assert off.status_code == 200
    assert off.json()["status"] == "已下架"

    on = client.patch(
        f"/api/items/{created['id']}/status",
        json={"status": "在售"},
        headers=_headers(token),
    )
    assert on.json()["status"] == "在售"

    sold = client.patch(
        f"/api/items/{created['id']}/status",
        json={"status": "已售出"},
        headers=_headers(token),
    )
    assert sold.json()["status"] == "已售出"


def test_other_cannot_change_status(client):
    owner = _login(client, "st_owner", "pass123")
    other = _login(client, "st_other", "pass123")
    created = client.post("/api/items", json=_payload(), headers=_headers(owner)).json()
    resp = client.patch(
        f"/api/items/{created['id']}/status",
        json={"status": "已下架"},
        headers=_headers(other),
    )
    assert resp.status_code == 403


def test_invalid_status_rejected(client):
    token = _login(client, "bad_status", "pass123")
    created = client.post("/api/items", json=_payload(), headers=_headers(token)).json()
    resp = client.patch(
        f"/api/items/{created['id']}/status",
        json={"status": "未知状态"},
        headers=_headers(token),
    )
    assert resp.status_code == 422


def test_create_rejects_bad_image(client):
    token = _login(client, "img_user", "pass123")
    resp = client.post(
        "/api/items",
        json=_payload(image="<script>alert(1)</script>"),
        headers=_headers(token),
    )
    assert resp.status_code == 422


def test_image_too_long_rejected(client):
    token = _login(client, "img_long", "pass123")
    long_image = "data:image/png;base64," + "a" * 400_001
    resp = client.post(
        "/api/items",
        json=_payload(image=long_image),
        headers=_headers(token),
    )
    assert resp.status_code == 422
