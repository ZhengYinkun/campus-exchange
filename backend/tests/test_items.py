"""物品接口测试：列表、搜索、详情、增改删、收藏。"""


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
    assert len(data) == 1
    assert data[0]["category"] == "交通工具"
    assert data[0]["campus"] == "河源校区"


def test_get_item_detail(client):
    first = client.get("/api/items").json()[0]
    resp = client.get(f"/api/items/{first['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == first["id"]


def test_item_not_found(client):
    resp = client.get("/api/items/9999")
    assert resp.status_code == 404


def test_create_item(client):
    payload = {
        "title": "二手台灯",
        "description": "备用",
        "category": "生活用品",
        "price": 15.0,
        "original_price": 30.0,
        "campus": "东校区",
        "condition": "八成新",
        "owner": "测试同学",
        "contact": "留言",
    }
    resp = client.post("/api/items", json=payload)
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] > 0
    assert body["status"] == "在售"


def test_create_item_validation(client):
    resp = client.post("/api/items", json={"title": "", "category": "", "price": -1})
    assert resp.status_code == 422


def test_update_item(client):
    first = client.get("/api/items").json()[0]
    payload = {
        "title": "改名后的物品",
        "description": "已更新",
        "category": "教材书籍",
        "price": 30.0,
        "original_price": 50.0,
        "campus": first["campus"],
        "condition": "九成新",
        "owner": first["owner"],
        "contact": first["contact"],
    }
    resp = client.put(f"/api/items/{first['id']}", json=payload)
    assert resp.status_code == 200
    assert resp.json()["title"] == "改名后的物品"


def test_toggle_favorite(client):
    first = client.get("/api/items").json()[0]
    resp = client.patch(f"/api/items/{first['id']}/favorite")
    assert resp.status_code == 200
    assert resp.json()["favorite"] is True


def test_delete_item(client):
    first = client.get("/api/items").json()[0]
    resp = client.delete(f"/api/items/{first['id']}")
    assert resp.status_code == 204
    assert client.get(f"/api/items/{first['id']}").status_code == 404


def test_delete_item_with_messages(client):
    payload = {
        "title": "临时待删物品",
        "description": "带留言的删除用例",
        "category": "生活用品",
        "price": 12.0,
        "original_price": 25.0,
        "campus": "西校区",
        "condition": "八成新",
        "owner": "测试同学",
        "contact": "留言",
    }
    item = client.post("/api/items", json=payload).json()
    client.post(f"/api/messages/{item['id']}", json={"sender": "买家", "content": "还在吗"})
    resp = client.delete(f"/api/items/{item['id']}")
    assert resp.status_code == 204
    assert client.get(f"/api/items/{item['id']}").status_code == 404
    assert client.get(f"/api/messages/{item['id']}").json() == []
