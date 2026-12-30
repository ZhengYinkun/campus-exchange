"""留言接口测试：发表留言、查看留言、删除本人留言与权限拦截。"""


def _login(client, username, password="pass123"):
    resp = client.post("/api/auth/account", json={"username": username, "password": password})
    assert resp.status_code == 200
    return resp.json()["token"]


def _headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_add_and_list_message(client):
    token = _login(client, "买家甲")
    item = client.get("/api/items").json()[0]
    resp = client.post(
        f"/api/messages/{item['id']}",
        json={"content": "还在吗？"},
        headers=_headers(token),
    )
    assert resp.status_code == 201
    msg = resp.json()
    assert msg["item_id"] == item["id"]
    # 署名以后端登录用户为准，前端传值不被采用。
    assert msg["sender"] == "买家甲"

    listed = client.get(f"/api/messages/{item['id']}")
    assert listed.status_code == 200
    assert any(m["content"] == "还在吗？" for m in listed.json())


def test_message_requires_login(client):
    item = client.get("/api/items").json()[0]
    resp = client.post(f"/api/messages/{item['id']}", json={"content": "还在吗？"})
    assert resp.status_code == 401


def test_message_on_missing_item(client):
    token = _login(client, "buyer")
    resp = client.post("/api/messages/9999", json={"content": "y"}, headers=_headers(token))
    assert resp.status_code == 404


def test_message_validation(client):
    token = _login(client, "buyer")
    item = client.get("/api/items").json()[0]
    resp = client.post(
        f"/api/messages/{item['id']}",
        json={"content": "   "},
        headers=_headers(token),
    )
    assert resp.status_code == 422


def test_owner_can_delete_message(client):
    token = _login(client, "alice")
    item = client.get("/api/items").json()[0]
    resp = client.post(
        f"/api/messages/{item['id']}",
        json={"content": "自用转出"},
        headers=_headers(token),
    )
    assert resp.status_code == 201
    msg_id = resp.json()["id"]

    deleted = client.delete(f"/api/messages/{msg_id}", headers=_headers(token))
    assert deleted.status_code == 204
    listed = client.get(f"/api/messages/{item['id']}").json()
    assert all(m["id"] != msg_id for m in listed)


def test_other_user_cannot_delete_message(client):
    item = client.get("/api/items").json()[0]
    owner = _login(client, "owner")
    resp = client.post(
        f"/api/messages/{item['id']}",
        json={"content": "私聊联系"},
        headers=_headers(owner),
    )
    msg_id = resp.json()["id"]

    other = _login(client, "bob")
    forbidden = client.delete(f"/api/messages/{msg_id}", headers=_headers(other))
    assert forbidden.status_code == 403
    listed = client.get(f"/api/messages/{item['id']}").json()
    assert any(m["id"] == msg_id for m in listed)


def test_delete_missing_message(client):
    token = _login(client, "nobody")
    resp = client.delete("/api/messages/9999", headers=_headers(token))
    assert resp.status_code == 404
