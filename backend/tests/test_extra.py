"""本轮新增功能测试：举报、留言箱、用户停用/重置密码、审计日志、CSV 导出。"""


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


def test_submit_report_and_admin_resolve(client):
    admin = _login(client, "admin")
    owner = _login(client, "report_owner")
    item = client.post("/api/items", json=_payload(), headers=_headers(owner)).json()

    reporter = _login(client, "reporter_a")
    submit = client.post(
        f"/api/reports/{item['id']}",
        json={"reason": "商品描述不符", "detail": "成色差很多"},
        headers=_headers(reporter),
    )
    assert submit.status_code == 201

    reports = client.get("/api/admin/reports", headers=_headers(admin)).json()
    assert len(reports) == 1
    report_id = reports[0]["id"]

    resolved = client.patch(f"/api/admin/reports/{report_id}?action=resolved", headers=_headers(admin))
    assert resolved.status_code == 200
    assert resolved.json()["status"] == "resolved"

    detail = client.get(f"/api/items/{item['id']}").json()
    assert detail["status"] == "已下架"


def test_report_reason_rejected(client):
    reporter = _login(client, "reporter_b")
    item = client.post("/api/items", json=_payload(), headers=_headers(reporter)).json()
    resp = client.post(
        f"/api/reports/{item['id']}",
        json={"reason": "不存在的原因", "detail": ""},
        headers=_headers(reporter),
    )
    assert resp.status_code == 422


def test_disable_and_reset_password_user(client):
    admin = _login(client, "admin")
    victim = _login(client, "victim_user")

    # 普通用户不可访问后台用户管理。
    plain = _login(client, "plain_victim")
    assert client.get("/api/admin/users", headers=_headers(plain)).status_code == 403

    # 取 victim 用户 id。
    users = client.get("/api/admin/users", headers=_headers(admin)).json()
    victim_row = next(u for u in users if u["username"] == "victim_user")

    off = client.patch(f"/api/admin/users/{victim_row['id']}/status?status=disabled", headers=_headers(admin))
    assert off.status_code == 200
    # 被停用账号会话已失效，请求受保护接口返回 401。
    assert client.get("/api/auth/me", headers=_headers(victim)).status_code == 401

    reset = client.post(f"/api/admin/users/{victim_row['id']}/reset-password", headers=_headers(admin))
    assert reset.status_code == 200
    assert len(reset.json()["temp_password"]) >= 6


def test_audit_log_recorded_after_admin_action(client):
    admin = _login(client, "admin")
    owner = _login(client, "audit_owner")
    item = client.post("/api/items", json=_payload(), headers=_headers(owner)).json()
    client.patch(
        f"/api/admin/items/{item['id']}/status",
        json={"status": "已下架"},
        headers=_headers(admin),
    )
    logs = client.get("/api/admin/audit-logs", headers=_headers(admin)).json()
    assert any(log["action"] == "调整状态" for log in logs)


def test_hot_keywords(client):
    owner = _login(client, "hot_owner")
    client.post("/api/items", json=_payload(title="机械键盘 红轴键盘"), headers=_headers(owner))
    resp = client.get("/api/items/hot-keywords")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
    assert len(resp.json()) <= 8


def test_export_csv(client):
    admin = _login(client, "admin")
    resp = client.get("/api/admin/export/items", headers=_headers(admin))
    assert resp.status_code == 200
    assert resp.text.startswith("\ufeff")
    assert "标题" in resp.text


def test_home_stats_total_and_campus_counts(client):
    owner = _login(client, "stats_owner")
    client.post("/api/items", json=_payload(title="台灯", campus="东校区"), headers=_headers(owner))
    client.post("/api/items", json=_payload(title="书包", campus="北校区"), headers=_headers(owner))

    resp = client.get("/api/items/stats")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] >= 2
    assert set(body["campus_counts"].keys()) == {"河源校区", "东校区", "西校区", "北校区", "白云校区"}
    assert body["campus_counts"]["东校区"] >= 1
    assert body["campus_counts"]["北校区"] >= 1


def test_inbox_aggregates_sent_and_received(client):
    owner = _login(client, "inbox_owner")
    buyer = _login(client, "inbox_buyer")
    item = client.post("/api/items", json=_payload(), headers=_headers(owner)).json()

    # 买家在卖家物品下留言（卖家收到）。
    client.post(
        f"/api/messages/{item['id']}", json={"content": "还在吗"}, headers=_headers(buyer)
    )
    # 卖家回复买家（我发出）。
    client.post(
        f"/api/messages/{item['id']}",
        json={"content": "在的，可面交"},
        headers=_headers(owner),
    )

    inbox = client.get("/api/messages/inbox/me", headers=_headers(owner)).json()
    # 卖家视角：自己回复的那条 + 自己物品下收到的那条，都应出现在留言箱。
    contents = [m["content"] for m in inbox]
    assert "还在吗" in contents
    assert "在的，可面交" in contents
