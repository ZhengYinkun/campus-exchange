# 校园二手物品交换平台

课程设计项目：前后端分离的校园二手物品交易网站，支持物品浏览、关键词与分类筛选、详情查看、留言咨询、收藏与发布。

## 技术栈

- 前端：Vue 3 + TypeScript + Vite + Pinia + Vue Router；通过 veaury 在 Vue3 主应用中嵌入 React 统计看板组件，实现跨框架集成
- 后端：FastAPI + SQLAlchemy + SQLite（可替换为其他数据库）
- 测试：前端 Vitest + v8 覆盖率，后端 pytest + pytest-cov
- 部署：前端 GitHub Pages，后端 Railway

## 目录结构

```
campus-exchange/
├── frontend/            # Vue3 前端工程
│   ├── src/
│   │   ├── views/       # 页面：首页、详情、发布
│   │   ├── store/       # Pinia 状态
│   │   ├── widget/      # 嵌入的 React 组件
│   │   └── api.ts       # 接口封装
├── backend/             # FastAPI 后端工程
│   ├── app/
│   │   ├── routers/     # 物品、留言接口
│   │   ├── models/      # 数据表模型
│   │   └── schemas.py   # 数据校验
│   └── tests/           # 后端接口测试
└── docs/                # 课程设计文档
```

## 本地运行

### 后端

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

接口文档：http://127.0.0.1:8000/docs

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端默认 http://127.0.0.1:5173，开发环境通过 Vite 代理把 `/api` 转发到 8000 端口。

## 测试

```bash
# 后端
cd backend
pytest --cov=app

# 前端
cd frontend
npm run test:coverage
```

## 接口一览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | /api/items | 物品列表，支持 keyword、category、campus 组合筛选 |
| GET | /api/items/{id} | 物品详情 |
| POST | /api/items | 发布物品 |
| PUT | /api/items/{id} | 修改物品 |
| PATCH | /api/items/{id}/favorite | 切换收藏 |
| DELETE | /api/items/{id} | 删除物品 |
| GET | /api/messages/{item_id} | 物品留言列表 |
| POST | /api/messages/{item_id} | 发表留言 |
| GET | /api/health | 健康检查 |

## 线上地址

- 前端：https://zhengyinkun.github.io/campus-exchange/
- 后端：https://campus-exchange-production-247bd1fa.up.railway.app

## 成员

24软件2班 郑银坤 2024034743132
