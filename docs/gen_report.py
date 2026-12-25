# -*- coding: utf-8 -*-
"""生成课程设计设计文档 docx。"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

OUT = r"C:\Users\zheng\Doubao\chats\2026-12-24\new-chat-2\campus-exchange\docs\校园二手物品交换平台-课程设计文档.docx"

doc = Document()

# 页面设置 A4 四边 2.5cm
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

# 正文默认样式
normal = doc.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(10.5)
normal._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')


def set_cn(run, font='宋体', size=10.5, bold=False, color=None):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_cn(r, '黑体', 18, True)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(12)


def h1(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_cn(r, '黑体', 14, True)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)


def h2(text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    set_cn(r, '黑体', 12, True)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)


def body(text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(21)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_cn(r, '宋体', 10.5)


def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    set_cn(r, '宋体', 10.5)


def table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = 'Table Grid'
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ''
        r = hdr[i].paragraphs[0].add_run(h)
        set_cn(r, '黑体', 10, True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            r = cells[i].paragraphs[0].add_run(str(v))
            set_cn(r, '宋体', 10)
    doc.add_paragraph()


# ============ 封面 ============
for _ in range(3):
    doc.add_paragraph()
title('校园二手物品交换平台课程设计文档')
for _ in range(2):
    doc.add_paragraph()
info = [
    ('项目名称', '校园二手物品交换平台'),
    ('课程名称', '课程设计'),
    ('班级', '24软件2班'),
    ('姓名', '郑银坤'),
    ('学号', '2024034743132'),
    ('完成日期', '2026 年 12 月'),
]
for k, v in info:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run(k + '：')
    set_cn(r1, '黑体', 12, True)
    r2 = p.add_run(v)
    set_cn(r2, '宋体', 12)
doc.add_page_break()

# ============ 1 引言 ============
h1('1 引言')
h2('1.1 项目背景')
body('校园里每年都有学生毕业搬离、课程更换教材和数码设备更新，大量还能继续使用的物品被闲置。同学之间直接交易缺少统一的信息渠道，教材、台灯、键盘、运动器材这类物品往往只能在班级群或朋友圈里零散转让，信息分散，匹配效率低。本项目面向校园场景做一个二手物品交换网站，让学生可以发布闲置物品、按关键词和分类查找、查看物品详情并留言咨询，减少物品闲置带来的浪费。')
h2('1.2 项目目标')
body('项目按前后端分离的方式实现，前端使用 Vue3 框架并在主应用中嵌入一个 React 组件，完成跨框架集成；后端使用 FastAPI 提供接口，数据存入数据库。系统需要覆盖物品发布、列表浏览、搜索筛选、详情查看、留言咨询和收藏等基本功能，并为主要逻辑编写单元测试，使组件级测试覆盖率达到课程要求的 50% 以上。项目最终部署到公开平台，提供可在线访问的网站地址和演示视频。')
h2('1.3 开发与运行环境')
table(
    ['类别', '选型', '说明'],
    [
        ['操作系统', 'Windows 11 / Linux 服务端', '本地开发 Windows，线上部署在云端 Linux 服务'],
        ['运行时', 'Node.js 22、Python 3.13', '前端构建运行在 Node，后端接口运行在 Python'],
        ['前端框架', 'Vue 3 + TypeScript + Vite', '主应用框架，类型由 TypeScript 约束'],
        ['跨框架组件', 'React 18 + veaury', '在 Vue3 页面中挂载 React 统计看板'],
        ['后端框架', 'FastAPI + SQLAlchemy', '接口服务与对象关系映射'],
        ['数据库', 'SQLite', '本地与部署默认使用文件型数据库，可替换'],
        ['测试', 'Vitest、pytest', '前端 v8 覆盖率，后端 pytest-cov 覆盖率'],
        ['部署', 'GitHub Pages、Railway', '前端静态站部署 GitHub Pages，后端接口部署 Railway'],
    ],
)

# ============ 2 需求分析 ============
h1('2 需求分析')
h2('2.1 功能需求')
body('系统按访客使用的路径划分功能，主要包括以下模块。')
bullet('物品列表：进入首页展示在架物品，按发布时间倒序排列，卡片显示分类、价格、标题、描述、成色和卖家。')
bullet('搜索与筛选：支持按标题或描述关键词模糊搜索，支持按教材书籍、生活用品、数码电子、运动户外、交通工具等分类筛选，两个条件可以组合使用。')
bullet('物品详情：查看单件物品的完整描述、成色、卖家和联系方式，并查看该物品下的全部留言。')
bullet('发布物品：填写标题、分类、价格、成色、卖家昵称、联系方式和描述，提交后写入数据库并跳转到详情页。')
bullet('留言咨询：在详情页填写昵称和留言内容，提交后追加到该物品的留言列表。')
bullet('收藏：对感兴趣的物品切换收藏状态，首页统计看板同步显示收藏数量。')
bullet('统计看板：首页顶部以 React 组件展示在架物品总数、收藏数量和平均价格，作为跨框架集成的嵌入模块。')
h2('2.2 非功能需求')
bullet('类型安全：前端业务代码使用 TypeScript 编写，后端接口入参出参由 Pydantic 模型校验。')
bullet('可测试性：接口封装与状态管理与视图分离，便于对工具函数、状态和组件编写单元测试。')
bullet('可部署性：前后端分别构建，前端输出静态文件，后端提供独立接口，可部署到不同平台。')
bullet('跨域支持：后端开启跨域中间件，允许前端站点跨域访问接口。')
h2('2.3 用户角色')
body('本期系统不做注册登录和权限分级，所有访问者按同一角色使用，既能浏览物品也能发布和留言。卖家信息由发布时填写的昵称和联系方式记录，不与账号绑定。')

# ============ 3 总体设计 ============
h1('3 总体设计')
h2('3.1 架构概览')
body('系统采用前后端分离结构。浏览器加载 Vue3 单页应用，页面通过 fetch 调用后端 REST 接口；后端接收请求后由路由层处理参数校验，调用数据访问层操作数据库，再把 JSON 结果返回前端。前端状态由 Pinia 集中管理，接口请求统一封装在 api 模块中，视图只负责渲染和交互事件。')
body('整体分层为：视图层（Vue 页面与 React 嵌入组件）、状态层（Pinia store）、接口层（api 封装）、服务层（FastAPI 路由）、数据层（SQLAlchemy 模型与 SQLite）。前后端通过 HTTP JSON 通信，接口路径统一以 /api 开头。')
h2('3.2 前端结构')
bullet('views：首页 HomeView、详情页 DetailView、发布页 PublishView。')
bullet('store：items 状态模块，维护列表、关键词、分类、加载态和统计值。')
bullet('widget：React 统计看板组件 StatsBoard 及其 Vue 适配封装。')
bullet('api.ts：按资源封装物品和留言的请求方法，统一处理基础路径与错误。')
h2('3.3 后端结构')
bullet('routers/items.py：物品的列表、详情、新增、修改、收藏切换和删除接口。')
bullet('routers/messages.py：留言列表和发表留言接口。')
bullet('models：Item 与 Message 数据表模型。')
bullet('schemas.py：请求与响应的数据校验模型。')
h2('3.4 跨框架集成方案')
body('课程要求前端主框架之外嵌入另一框架的组件。本项目主应用使用 Vue3，嵌入的统计看板使用 React 编写，通过 veaury 提供的 applyReactInVue 把 React 组件包装成 Vue 可直接使用的适配组件，在 Vue 页面中以普通子组件的方式传入在架数量、收藏数量和平均价格，React 组件内部完成三个统计卡片的渲染。选择这种方案的原因是不需要把两个工程分别构建再通过远程模块加载，依赖在同一前端工程内管理，本地开发和部署步骤更简单，也便于在一个测试工程内同时覆盖 Vue 页面和 React 组件。')

# ============ 4 技术选型 ============
h1('4 技术选型与说明')
h2('4.1 前端框架选择')
body('主框架选用 Vue3，配合 Vite 构建。Vue3 的组合式 API 与 Pinia 状态管理结构清晰，单文件组件便于拆分页面；Vite 开发启动快，生产构建产物经过压缩后体积较小。项目使用 TypeScript 为接口数据、状态和组件属性提供类型约束，减少字段拼写错误。')
h2('4.2 后端框架选择')
body('后端选用 FastAPI。它基于 Python 类型注解自动生成接口文档，参数校验由 Pydantic 完成，开发时可以直接在浏览器查看 /docs 接口页面。ORM 使用 SQLAlchemy，把数据表映射为 Python 类，业务代码不直接拼接 SQL。数据库先用 SQLite，部署和本地运行都不需要额外安装数据库服务，后续如需切换 MySQL 或 PostgreSQL，只需修改连接串。')
h2('4.3 测试框架选择')
body('前端使用 Vitest，与 Vite 工程配置兼容，可以直接解析 TypeScript 和 Vue 单文件组件；覆盖率由 v8 提供。后端使用 pytest 编写接口测试，配合 TestClient 发起请求，覆盖率由 pytest-cov 统计。测试中使用内存数据库隔离用例，避免相互污染。')
h2('4.4 选型取舍')
body('项目没有引入用户登录、消息推送和图片上传等模块，一方面控制工作量在课程设计范围内，另一方面把跨框架集成、类型约束和测试覆盖率这几项评分点做扎实。图片字段先保留在数据模型中，页面以占位方式展示，后续可以接入对象存储。')

# ============ 5 数据库设计 ============
h1('5 数据库设计')
h2('5.1 数据表说明')
body('系统包含两张核心数据表：物品表 items 和留言表 messages。留言表通过 item_id 关联物品表，一条物品可以对应多条留言。')
h2('5.2 物品表 items')
table(
    ['字段', '类型', '说明'],
    [
        ['id', '整数', '主键，自增'],
        ['title', '字符串(100)', '物品标题，非空'],
        ['description', '文本', '物品描述'],
        ['category', '字符串(30)', '分类，索引字段'],
        ['price', '浮点', '价格，单位元，不小于 0'],
        ['condition', '字符串(20)', '成色：全新/九成新/八成新/有磨损'],
        ['owner', '字符串(30)', '卖家昵称，索引字段'],
        ['contact', '字符串(50)', '联系方式'],
        ['image', '字符串(200)', '图片地址，预留字段'],
        ['favorite', '布尔', '是否收藏'],
        ['status', '字符串(20)', '在售/已售出/下架'],
        ['created_at', '日期时间', '发布时间'],
    ],
)
h2('5.3 留言表 messages')
table(
    ['字段', '类型', '说明'],
    [
        ['id', '整数', '主键，自增'],
        ['item_id', '整数', '关联物品表主键，外键'],
        ['sender', '字符串(30)', '留言者昵称'],
        ['content', '文本', '留言内容'],
        ['created_at', '日期时间', '留言时间'],
    ],
)
h2('5.4 关系与约束')
body('留言表 item_id 为外键，指向物品表 id。发表留言时后端先校验对应物品是否存在，物品不存在则返回 404，避免产生悬空留言。物品删除后，其留言记录不再被接口查询到。价格字段在入参校验中限制为非负数，标题、卖家昵称等必填字段在 Pydantic 模型中做长度和非空校验。')

# ============ 6 接口设计 ============
h1('6 接口设计')
body('接口遵循 REST 风格，返回 JSON，资源分为物品和留言两组。')
table(
    ['方法', '路径', '功能', '关键参数'],
    [
        ['GET', '/api/items', '物品列表', 'keyword 关键词、category 分类'],
        ['GET', '/api/items/{id}', '物品详情', '路径参数 id'],
        ['POST', '/api/items', '发布物品', '标题、分类、价格、成色、卖家等'],
        ['PUT', '/api/items/{id}', '修改物品', '物品完整信息'],
        ['PATCH', '/api/items/{id}/favorite', '切换收藏', '无请求体'],
        ['DELETE', '/api/items/{id}', '删除物品', '路径参数 id'],
        ['GET', '/api/messages/{item_id}', '留言列表', '路径参数 item_id'],
        ['POST', '/api/messages/{item_id}', '发表留言', 'sender、content'],
        ['GET', '/api/health', '健康检查', '无'],
    ],
)
body('列表接口在有关键词时对标题和描述做模糊匹配，有分类条件时再按分类过滤，两个条件为且的关系。详情、修改、删除和收藏接口在记录不存在时返回 404。新增物品成功返回 201，删除成功返回 204。')

# ============ 7 前端实现 ============
h1('7 前端实现')
h2('7.1 状态管理')
body('items 状态模块维护物品列表、关键词、分类、加载标识和错误信息。列表加载完成后计算收藏数量和平均价格：收藏数量由过滤收藏项得到，平均价格在列表为空时返回 0，非空时为价格总和除以数量并保留两位小数。搜索条件变化后重新调用列表接口，接口异常时把错误信息写入状态，页面渲染错误提示。')
h2('7.2 页面实现')
body('首页顶部放置 React 统计看板，下方是搜索框、分类下拉和搜索按钮。物品以卡片网格排列，点击卡片跳转到详情页。详情页展示物品信息和留言列表，底部表单填写昵称和留言内容，发送后重新拉取留言。发布页表单对标题和昵称做非空校验，填写完整后调用创建接口，成功后跳转到新物品详情页。')
h2('7.3 跨框架组件挂载')
body('React 统计看板接收 total、favoriteCount、avgPrice 三个属性，内部渲染三张统计卡片。Vue 适配组件通过 applyReactInVue 包装后，在 Vue 模板中传入相同的属性值。两个框架各自保留自己的渲染逻辑，跨框架的数据传递通过普通 props 完成，不共享状态，避免双向绑定带来的复杂度。')
h2('7.4 接口封装')
body('api 模块统一拼接基础路径，列表接口把关键词和分类放入查询参数并做 URL 编码，POST 和 PUT 请求设置 JSON 请求头并序列化请求体。响应非 2xx 时读取错误文本抛出异常，由视图层捕获后提示。')

# ============ 8 后端实现 ============
h1('8 后端实现')
h2('8.1 数据访问与校验')
body('路由层函数从依赖注入中获取数据库会话，查询物品后交给 Pydantic 模型序列化。物品列表查询支持关键词和分类条件组合；收藏切换读取当前记录后翻转 favorite 字段并提交；删除接口先取记录再执行删除。留言接口按物品 ID 查询留言列表，发表留言前校验物品存在性。')
h2('8.2 跨域与启动')
body('后端注册 CORSMiddleware，允许前端站点跨域访问。数据库表在应用启动时创建，表为空时写入五条示例物品，便于演示页面直接展示内容。连接串通过环境变量 DATABASE_URL 读取，默认指向本地 SQLite 文件。')
h2('8.3 错误处理')
body('记录不存在的接口返回 404 并携带中文提示；请求体字段不满足模型校验时由 FastAPI 返回 422。后端不主动捕获业务异常包装成统一格式，便于测试中断言状态码和错误分支。')

# ============ 9 测试 ============
h1('9 测试设计与结果')
h2('9.1 测试策略')
body('测试按接口和前端逻辑分别编写。后端使用 FastAPI TestClient 调用真实接口，覆盖列表、搜索、分类筛选、详情、不存在记录、新增、参数校验、修改、收藏切换、删除和留言发表等分支；前端测试覆盖状态管理、接口封装、React 看板组件和三个 Vue 页面的挂载、提交、错误提示与收藏操作。')
h2('9.2 覆盖率结果')
body('后端 pytest 共 14 个用例全部通过，语句覆盖率约 94%；前端 Vitest 共 19 个用例全部通过，语句覆盖率约 92%，均高于课程要求的 50%。覆盖率统计排除了类型声明、路由配置和测试文件本身。')
table(
    ['端', '测试框架', '用例数', '语句覆盖率'],
    [
        ['后端', 'pytest + pytest-cov', '14', '约 94%'],
        ['前端', 'Vitest + v8', '19', '约 92%'],
    ],
)
h2('9.3 典型用例')
bullet('搜索关键词：输入“教材”后结果中标题或描述包含关键词。')
bullet('分类筛选：选择数码电子后结果分类字段一致。')
bullet('新增校验：标题和价格不合法时返回 422。')
bullet('留言拦截：对不存在的物品发表留言返回 404。')
bullet('前端空列表：无物品时收藏数量和平均价格为 0。')

# ============ 10 部署 ============
h1('10 部署与运行说明')
h2('10.1 本地运行')
body('后端进入 backend 目录安装依赖后启动 uvicorn，默认端口 8000，接口文档在 /docs。前端进入 frontend 目录执行 npm install 后 npm run dev，开发环境通过 Vite 代理把 /api 转发到后端端口。')
h2('10.2 线上部署')
body('前端构建产物为静态文件，通过 GitHub Actions 发布到 GitHub Pages；后端部署到 Railway，启动命令为 uvicorn app.main:app，健康检查路径 /api/health。前端环境变量中填写后端线上地址，使浏览器跨域访问接口。线上地址：前端 https://zhengyinkun.github.io/campus-exchange/ ，后端 https://campus-exchange-production-247bd1fa.up.railway.app 。')
h2('10.3 提交与交付')
body('代码提交到公开 Git 仓库，仓库包含前后端工程、测试、文档和部署配置。交付物包括仓库地址、前端部署地址、后端接口地址和约两分钟的演示视频。')

# ============ 11 问题与亮点 ============
h1('11 技术难点与项目亮点')
h2('11.1 跨框架集成难点')
body('Vue 和 React 的渲染机制不同，直接在 Vue 模板中写 React 元素无法被 Vue 编译器处理。本项目先用 veaury 把 React 组件包装为 Vue 适配组件，再在 Vue 页面中以子组件方式使用，属性单向传入，避免两个框架互相修改对方状态。测试阶段分别对 React 组件和 Vue 页面编写用例，确认属性传递和渲染结果正确。')
h2('11.2 测试隔离')
body('后端测试最初使用文件型数据库时用例之间相互影响，改为内存 SQLite 并使用单连接池共享表结构后，用例数据互不污染。前端对 fetch 做 mock，不依赖真实后端即可验证请求参数和错误分支。')
h2('11.3 项目亮点')
bullet('主框架 Vue3 中嵌入 React 统计看板，完成跨框架组件集成。')
bullet('前后端业务代码均使用 TypeScript / Python 类型约束，接口入参出参有校验。')
bullet('状态管理、接口封装和视图分层清晰，前后端测试覆盖率均超过 50%。')
bullet('部署配置随仓库提交，前端静态站与后端接口分别部署，可在线访问。')

# ============ 12 界面与交互说明 ============
h1('12 界面与交互说明')
h2('12.1 首页')
body('首页顶部是站点名称和导航链接，导航可在首页与发布页之间切换。统计看板位于首页上方，三张卡片分别显示在架物品数量、收藏数量和平均价格，该看板由 React 组件渲染。看板下方是搜索区，左侧输入框用于填写标题或描述关键词，右侧下拉框选择分类，点击搜索按钮后请求后端列表接口。搜索结果以卡片网格排列，每张卡片显示分类标签、价格、标题、简短描述、卖家昵称和成色。页面在加载时显示加载提示，接口异常时显示错误文字，没有匹配结果时提示暂无符合条件的物品。')
h2('12.2 详情页')
body('详情页左侧为物品信息，包含标题、描述、成色、卖家和联系方式，收藏按钮在信息区下方；右侧为留言区，按时间顺序展示已有留言。留言表单包含昵称输入框和留言内容输入框，填写后点击发送按钮提交，成功后留言列表刷新。点击卡片进入详情页时，页面同时请求物品详情和该物品的留言列表。')
h2('12.3 发布页')
body('发布页表单包含标题、分类、价格、成色、卖家昵称、联系方式和描述。分类和成色使用下拉选择，价格输入为数字。标题或卖家昵称为空时页面不提交请求并给出提示；填写完整后调用创建接口，成功后跳转到新物品详情页。')

# ============ 13 开发过程 ============
h1('13 开发过程记录')
h2('13.1 阶段划分')
body('开发按脚手架搭建、后端接口、前端页面、跨框架组件、测试补充和部署配置的顺序推进。先确定前后端工程目录和依赖清单，再实现后端数据表模型与接口，随后完成前端页面和状态管理，最后补充测试用例和部署配置。每完成一个模块都运行对应测试，确认通过后再进入下一阶段。')
h2('13.2 遇到的问题')
body('后端测试初期使用文件型数据库，用例之间的数据会残留，导致列表数量断言不稳定；改为内存数据库并使用单连接静态池后，表结构和数据在同一条连接内共享，用例隔离问题解决。跨框架组件最初尝试直接在 Vue 模板中引用 React 元素，Vue 编译器无法识别，改为通过适配库包装后正常挂载。前端接口请求在中文关键词下出现编码问题，统一由查询参数序列化并在测试中断言解码后的结果，确认编码正确。')
h2('13.3 代码组织约定')
body('前端把请求方法按资源集中在 api 模块，视图不直接拼接地址；状态变化集中在 Pinia store，组件只读取状态和触发动作。后端把路由、模型和校验模型分文件存放，避免单文件过长。命名上接口路径使用名词复数，数据表字段使用下划线风格，前端类型定义单独放在 types 文件中。')

# ============ 14 部署清单 ============
h1('14 部署清单')
bullet('后端依赖清单：FastAPI、Uvicorn、SQLAlchemy、Pydantic、pytest、httpx。')
bullet('前端依赖清单：Vue3、Vue Router、Pinia、React、React DOM、veaury、Vite、Vitest。')
bullet('后端启动：安装依赖后执行 uvicorn app.main:app，监听服务端提供的端口。')
bullet('前端构建：执行 npm run build，输出静态目录，通过 GitHub Actions 发布到 GitHub Pages。')
bullet('环境变量：前端填写后端接口线上地址；后端数据库连接串通过环境变量配置，默认 SQLite。')
bullet('交付核对：仓库设为公开，前端和后端地址可访问，演示视频对应主要操作路径。')

# ============ 15 总结 ============
h1('15 总结')
body('本项目完成了校园二手物品交换网站的基本功能，覆盖物品发布、浏览、搜索筛选、详情、留言和收藏，前端在 Vue3 主应用中嵌入 React 组件实现跨框架集成，后端提供 REST 接口并使用数据库存储，前后端单元测试覆盖率均达到课程要求。通过本次课程设计，梳理了前后端分离项目从需求分析、架构分层、数据库设计、接口实现到测试和部署的完整流程，也在跨框架组件挂载和测试数据隔离上积累了实际经验。后续可以补充用户登录、图片上传、物品上下架管理和聊天功能，把交易流程做得更完整。')

# ============ 附录 ============
h1('附录 A 目录结构')
body('campus-exchange/frontend/src 下包含 views、store、widget 和 api.ts；backend/app 下包含 routers、models、schemas.py 和 main.py；tests 目录存放后端接口测试；docs 目录存放本设计文档。')
h1('附录 B 接口字段示例')
body('发布物品请求体示例字段包括 title、description、category、price、condition、owner、contact、image、favorite、status。留言请求体字段包括 sender 和 content。列表查询参数 keyword 对应标题或描述模糊匹配，category 对应分类精确匹配。')

doc.save(OUT)
print('saved:', OUT)
