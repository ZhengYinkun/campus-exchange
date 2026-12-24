"""留言接口测试：发表留言、查看留言、物品不存在时拦截。"""


def test_add_and_list_message(client):
    item = client.get("/api/items").json()[0]
    resp = client.post(f"/api/messages/{item['id']}", json={"sender": "买家甲", "content": "还在吗？"})
    assert resp.status_code == 201
    msg = resp.json()
    assert msg["item_id"] == item["id"]

    listed = client.get(f"/api/messages/{item['id']}")
    assert listed.status_code == 200
    assert any(m["content"] == "还在吗？" for m in listed.json())


def test_message_on_missing_item(client):
    resp = client.post("/api/messages/9999", json={"sender": "x", "content": "y"})
    assert resp.status_code == 404


def test_message_validation(client):
    item = client.get("/api/items").json()[0]
    resp = client.post(f"/api/messages/{item['id']}", json={"sender": "", "content": ""})
    assert resp.status_code == 422
