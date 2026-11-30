---
name: fastapi-crud
description: 当需要从零搭建或按阶段重构 FastAPI 项目，并依次完成路由参数、目录拆分、SQLAlchemy 2.0 异步 MySQL 接入、完整 CRUD、JWT 鉴权与 pytest 异步测试时，使用该技能。适用于以 uv 管理依赖、要求 ORM 模型与 Pydantic 模型分离、需要独立测试数据库和独立提交分支的项目。
---

# FastAPI 分阶段搭建流程

## 阶段顺序与验收标准

### 阶段 1：路由和参数
- 任务：先写路径参数、查询参数、Pydantic 请求体接口，用内存数据起步。
- 验收：三个接口可直接调用；每个接口有一行注释说明演示点；参数校验交给 FastAPI。

### 阶段 2：项目结构拆分
- 任务：拆成 `app/main.py`、`app/routers/`、`app/models.py`、`app/database.py`，用 `APIRouter` 注册路由。
- 验收：旧入口文件已删除；入口只负责建 app 和注册路由；OpenAPI 路径不变。

### 阶段 3：接入数据库
- 任务：用 `DeclarativeBase` 定义 ORM 模型、`async_sessionmaker` 管理会话、`Depends(get_db)` 注入；先只改数据库层和 GET。
- 验收：GET 走真实 MySQL；启动时自动建表；不存在的 id 返回 404；不直接返回 ORM 对象。

### 阶段 4：完整 CRUD 与错误处理
- 任务：补全 POST/GET 列表（skip/limit）/PUT/DELETE，列表响应带总数，每个接口指定 `response_model`。
- 验收：CRUD 全通；分页和总数正确；查询不存在的 id 一律 404；响应中无 ORM 对象。

### 阶段 5：鉴权
- 任务：注册用 passlib + bcrypt 哈希密码；登录用 `OAuth2PasswordRequestForm` 返回 JWT；用 `HTTPBearer` 写 `get_current_user`；写接口加登录校验，GET 保持公开。
- 验收：响应和数据库都没有明文密码；无 token 访问 POST/PUT/DELETE 返回 401；带 token 可写；GET 无需 token。

### 阶段 6：测试
- 任务：用 pytest + httpx `AsyncClient` 覆盖注册、登录、创建 item、404、401，使用独立测试数据库。
- 验收：pytest 全绿；测试库与开发库隔离；每个用例前重建表。

### 提交
- 任务：从 `master` 迁出工作分支，分阶段提交并推送远程。
- 验收：`master` 无直接提交；远程分支存在；本地调试文件已进 `.gitignore`。

## 踩过的坑

- ORM 模型和 Pydantic 模型不要混用：ORM 只负责查询与落库，响应一律显式转换成 Pydantic 模型；列表接口单独定义带 `total` 的响应模型。
- 密码绝不能明文存储或出现在响应里：注册时只用 bcrypt 哈希后入库，响应模型不包含密码字段。
- 分页要先查总数再做 `offset/limit`，否则总数会被分页结果截断。
- 鉴权依赖只加在写接口；`HTTPBearer(auto_error=False)` 需要手动抛出 401。
- 测试必须用独立数据库；Windows 下跨事件循环复用连接池会报 `Event loop is closed`，测试环境应使用 `NullPool` 并在每个用例前重建表。
- uv 项目用 `pyproject.toml` + `uv.lock` 管理依赖，不需要另建 `requirements.txt`；需要可复现安装时应提交 `uv.lock`。
- `.gitignore` 要提前写：虚拟环境、缓存、IDE 配置、本地调试文件；已经跟踪过的文件需要 `git rm --cached` 才会真正被忽略。
