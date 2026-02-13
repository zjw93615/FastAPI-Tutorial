## Context

本项目是一个全新的企业级 FastAPI 后端脚手架，目标是为团队提供标准化的项目起点。当前没有已有代码需要迁移或兼容。技术栈锁定为 Python 3.10+ / FastAPI 0.100+ / SQLAlchemy 2.0 (async) / MySQL 8.0 / Redis / Pydantic v2。

约束条件：
- 异步优先：所有 I/O 操作（数据库、Redis、外部调用）MUST 使用异步接口
- 分层架构：严格遵循 routes → services → repositories 单向依赖，禁止跨层调用
- 安全性：JWT 使用 RS256 非对称加密，密码使用 bcrypt，敏感配置通过环境变量注入
- Python 3.10+ 特性可用：`match` 语句、类型联合 `X | Y`、`ParamSpec` 等

## Goals / Non-Goals

**Goals:**
- 提供开箱即用的项目骨架，包含认证、权限、示例业务模块
- 建立清晰的分层架构规范，确保代码可维护、可扩展
- 实现统一的异常处理、响应格式、日志标准
- 支持多环境配置隔离（开发/生产/测试）
- 确保新增业务模块只需添加文件，不需修改已有代码

**Non-Goals:**
- 不包含前端代码或前端集成
- 不实现微服务拆分或消息队列（但架构支持未来演进）
- 不包含 CI/CD 流水线配置（可后续补充）
- 不编写完整的单元测试/集成测试用例（仅预留目录结构）
- 不实现 OAuth2 第三方登录、SSO 等高级认证方式
- 不实现接口限流（作为可选扩展，本期不做）
- 不做数据库读写分离

## Decisions

### Decision 1: 项目目录结构

采用以下扁平模块化结构：

```
project-root/
├── main.py                     # 应用入口，创建 FastAPI app
├── requirements.txt            # 依赖清单
├── .env.example                # 环境变量模板
├── alembic.ini                 # Alembic 配置
├── alembic/                    # 数据库迁移
│   ├── env.py
│   └── versions/
├── app/
│   ├── __init__.py
│   ├── core/                   # 核心引导：app 工厂、生命周期事件
│   │   ├── __init__.py
│   │   ├── app_factory.py      # create_app() 工厂函数
│   │   └── lifespan.py         # startup/shutdown 事件
│   ├── config/                 # 配置管理
│   │   ├── __init__.py
│   │   └── settings.py         # Pydantic BaseSettings
│   ├── models/                 # SQLAlchemy ORM 模型
│   │   ├── __init__.py
│   │   ├── base.py             # DeclarativeBase + 公共字段
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── permission.py
│   │   └── article.py
│   ├── schemas/                # Pydantic v2 请求/响应模型
│   │   ├── __init__.py
│   │   ├── common.py           # 通用响应模型
│   │   ├── user.py
│   │   ├── auth.py
│   │   ├── role.py
│   │   ├── permission.py
│   │   └── article.py
│   ├── repositories/           # 数据访问层
│   │   ├── __init__.py
│   │   ├── base.py             # BaseRepository 泛型基类
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── permission.py
│   │   └── article.py
│   ├── services/               # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── permission.py
│   │   └── article.py
│   ├── routes/                 # API 路由层
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── permission.py
│   │   └── article.py
│   ├── dependencies/           # FastAPI 依赖注入
│   │   ├── __init__.py
│   │   ├── database.py         # get_db
│   │   ├── redis.py            # get_redis
│   │   ├── auth.py             # get_current_user
│   │   └── permission.py       # require_permissions
│   ├── middlewares/            # 中间件
│   │   ├── __init__.py
│   │   ├── request_id.py
│   │   ├── request_logging.py
│   │   └── exception_capture.py
│   ├── utils/                  # 工具函数
│   │   ├── __init__.py
│   │   ├── security.py         # bcrypt、JWT 工具
│   │   ├── response.py         # 统一响应构建器
│   │   ├── exceptions.py       # 自定义异常类
│   │   ├── error_codes.py      # 业务错误码常量
│   │   ├── logging.py          # Loguru 配置
│   │   └── context.py          # contextvars (request_id, user_id)
│   └── db/                     # 数据库连接管理
│       ├── __init__.py
│       └── session.py          # engine + session factory
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── unit/
│   └── integration/
└── logs/                       # 日志输出目录 (gitignored)
```

**Rationale**: 按职责扁平分层（而非按功能域分包），在中小型项目中更直观，文件数可控。当项目增长到需要拆分微服务时，可以按 domain 重组为 `app/domains/{user,article}/` 结构。

**Alternatives considered**:
- Domain-Driven 分包 (`app/user/routes.py`, `app/user/service.py`)：适合大型项目，但初期增加导航成本，暂不采用。
- 单文件模式：不适合企业级项目，难以维护。

### Decision 2: 异步数据库架构

```python
# app/db/session.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

engine = create_async_engine(
    settings.DATABASE_URL,       # mysql+aiomysql://user:pass@host:3306/db
    pool_size=10,
    max_overflow=20,
    pool_recycle=3600,
    pool_pre_ping=True,
    echo=settings.DEBUG,
)

AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
```

**Rationale**: `expire_on_commit=False` 避免提交后访问属性触发隐式加载（异步模式下不支持 lazy load）。`pool_pre_ping` 确保连接健康。

**Alternatives considered**:
- `databases` 库：功能较弱，不支持 ORM relationships，排除。
- `tortoise-orm`：社区较小，与 Pydantic v2 集成不如 SQLAlchemy 成熟。

### Decision 3: 泛型 Repository 基类

```python
# app/repositories/base.py
from typing import TypeVar, Generic, Type
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar("ModelType")

class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get_by_id(self, id: int) -> ModelType | None: ...
    async def get_list(self, page: int, page_size: int, filters: dict) -> tuple[list[ModelType], int]: ...
    async def create(self, obj_in: dict) -> ModelType: ...
    async def update(self, id: int, obj_in: dict) -> ModelType: ...
    async def soft_delete(self, id: int) -> None: ...
```

**Rationale**: 泛型基类消除各模块重复的 CRUD 代码，具体 Repository 只需继承并添加特有查询方法。`soft_delete` 设置 `is_deleted=True` 而非物理删除。

### Decision 4: JWT RS256 双令牌策略

```
Access Token:
  - 算法: RS256 (私钥签名, 公钥验证)
  - 有效期: 30 分钟 (可配置)
  - Claims: sub(user_id), username, roles[], jti(UUID), exp, iat
  - 用途: API 请求认证

Refresh Token:
  - 算法: RS256
  - 有效期: 7 天 (可配置)
  - Claims: sub(user_id), jti(UUID), exp, iat, type="refresh"
  - 用途: 获取新的 access token
  - 轮转: 每次使用后旧 token 失效，签发新 token
```

**Rationale**: RS256 非对称加密允许服务间共享公钥验证 token 而无需暴露私钥，为未来微服务架构做准备。双令牌分离认证频率和安全性。

**Alternatives considered**:
- HS256 对称加密：更简单但微服务环境下需共享密钥，安全性较低。
- OAuth2 + OIDC：过于复杂，不适合单体脚手架初期。

### Decision 5: RBAC 数据模型

```
users ──┐
        ├──> user_roles <──┐
        │                  │
        │                roles ──> role_permissions <── permissions
        │
        └── articles (author_id FK)
```

四表设计：`users`, `roles`, `permissions`, `role_permissions`(多对多), `user_roles`(多对多)。

**权限校验流程**:
1. `get_current_user` 解码 JWT → 获取 user_id
2. 查询 user → user_roles → roles → role_permissions → permissions
3. `require_permissions(["article:create"])` 检查用户权限集合是否包含所需权限
4. super_admin 角色跳过权限检查

**Rationale**: 经典 RBAC0 模型，简洁且覆盖绝大多数企业场景。权限以 `resource:action` 格式（如 `article:create`）定义，粒度适中。

### Decision 6: 统一响应 + 异常处理架构

```
请求 → 中间件链 → 路由 → 服务 → 仓库
                              ↓ (异常)
                    AppException(code, message, http_status)
                              ↓
                    全局异常处理器
                              ↓
                    {"code": N, "message": "...", "data": null, "request_id": "..."}
```

错误码分段：
- `0`: 成功
- `1000-1999`: 认证错误 (INVALID_CREDENTIALS=1001, TOKEN_EXPIRED=1002, TOKEN_REVOKED=1003)
- `2000-2999`: 权限错误 (INSUFFICIENT_PERMISSIONS=2001)
- `3000-3999`: 资源错误 (RESOURCE_NOT_FOUND=3001, RESOURCE_CONFLICT=3002)
- `4000-4999`: 校验错误 (VALIDATION_ERROR=4001)
- `5000-5999`: 系统错误 (INTERNAL_ERROR=5000)

**Rationale**: 业务错误码独立于 HTTP 状态码，允许更细粒度的客户端错误处理。全局异常处理器确保所有响应格式一致，无泄露的原始异常信息。

### Decision 7: 请求上下文传播（contextvars）

```python
# app/utils/context.py
from contextvars import ContextVar

request_id_var: ContextVar[str | None] = ContextVar("request_id", default=None)
user_id_var: ContextVar[int | None] = ContextVar("user_id", default=None)
```

中间件在请求入口设置 `request_id_var`，认证依赖设置 `user_id_var`。Loguru 通过 `patcher` 或 `filter` 自动从 contextvars 读取字段注入到每条日志。

**Rationale**: `contextvars` 是 Python 原生异步上下文解决方案，避免显式传参，线程安全且协程隔离。

### Decision 8: 中间件执行顺序

```
请求 → ExceptionCapture → CORS → RequestID → RequestLogging → [路由处理] → 响应
```

FastAPI/Starlette 中间件注册顺序与执行顺序相反（后注册的先执行外层）。因此代码注册顺序为：
1. `app.add_middleware(RequestLoggingMiddleware)`  — 最内层
2. `app.add_middleware(RequestIDMiddleware)`
3. `app.add_middleware(CORSMiddleware, ...)`
4. `app.add_middleware(ExceptionCaptureMiddleware)` — 最外层

**Rationale**: ExceptionCapture 在最外层确保所有异常都被捕获；CORS 在异常捕获内层确保错误响应也带 CORS 头；RequestID 在日志之前设置确保日志能记录 request_id。

### Decision 9: 配置管理策略

```python
# app/config/settings.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # App
    APP_NAME: str = "FastAPI Enterprise"
    APP_ENV: str = "development"  # development | production | test
    DEBUG: bool = True

    # Database
    DATABASE_URL: str  # 必填，无默认值

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    ...

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        frozen=True,  # 运行时不可变
    )
```

**Rationale**: Pydantic Settings 提供类型安全的配置校验，`frozen=True` 防止运行时意外修改。敏感配置（DATABASE_URL、JWT 密钥路径）无默认值，确保部署时必须显式提供。

### Decision 10: 依赖版本锁定

核心依赖及版本范围：

| 包名 | 版本 | 说明 |
|------|------|------|
| fastapi | >=0.100,<1.0 | Web 框架 |
| uvicorn[standard] | >=0.23 | ASGI 服务器 |
| sqlalchemy[asyncio] | >=2.0 | 异步 ORM |
| aiomysql | >=0.2.0 | MySQL 异步驱动 |
| redis[hiredis] | >=5.0 | Redis 异步客户端 |
| pydantic | >=2.0 | 数据校验 |
| pydantic-settings | >=2.0 | 配置管理 |
| PyJWT | >=2.8 | JWT 编解码 |
| cryptography | >=41.0 | RSA 密钥支持 |
| bcrypt | >=4.0 | 密码哈希 |
| loguru | >=0.7 | 日志框架 |
| alembic | >=1.12 | 数据库迁移 |
| python-multipart | >=0.0.6 | 表单数据支持 |

## Risks / Trade-offs

- **单体架构扩展性** → 通过模块化分层设计缓解，未来可按 domain 边界拆分微服务。当前阶段单体架构降低部署复杂度。
- **RS256 密钥管理** → 需要生成和安全存储 RSA 密钥对。README 中提供密钥生成命令，生产环境应使用密钥管理服务（KMS）。
- **Redis 单点依赖** → 缓存和令牌黑名单依赖 Redis。若 Redis 不可用，令牌黑名单功能降级（已注销的 token 在 Redis 恢复前可能仍然有效）。可通过 Redis Sentinel/Cluster 缓解。
- **权限数据热查询** → 每次鉴权请求需查询用户权限。可通过 Redis 缓存用户权限集合缓解，缓存 TTL 与角色变更时的主动失效策略结合。
- **Loguru 与标准库日志兼容** → 第三方库使用标准库 logging，需配置 Loguru 拦截标准库日志以统一输出格式。
- **aiomysql 维护状态** → aiomysql 更新频率较低，备选方案为 asyncmy。当前 aiomysql 稳定可用，若未来遇到兼容性问题可切换驱动（仅需改 DATABASE_URL 协议前缀）。

## Migration Plan

本项目为全新脚手架，无需迁移已有数据或代码。部署步骤：

1. 克隆项目并安装依赖 (`pip install -r requirements.txt`)
2. 复制 `.env.example` 为 `.env` 并填写配置
3. 生成 RSA 密钥对 (`openssl genrsa -out private.pem 2048 && openssl rsa -in private.pem -pubout -out public.pem`)
4. 创建 MySQL 数据库
5. 运行数据库迁移 (`alembic upgrade head`)
6. 启动服务 (`python main.py` 或 `uvicorn main:app --reload`)

**回滚策略**: 无需回滚，全新项目。

## Open Questions

- **是否需要接口版本管理 (`/api/v1/`, `/api/v2/`)**：当前采用 v1 前缀，是否需要更灵活的版本路由机制？→ 暂定 v1 前缀，后续需要时扩展
- **权限缓存策略**：用户权限是否需要缓存到 Redis 以减少 DB 查询？缓存失效策略如何？→ 初期不缓存，视性能需求后续添加
- **数据库连接池参数是否需要更细粒度调优**：pool_size=10 和 max_overflow=20 是否满足预期并发量？→ 可通过配置文件调整
- **是否需要支持 asyncmy 作为替代驱动**：aiomysql 和 asyncmy 的选择？→ 当前锁定 aiomysql，预留驱动切换能力
