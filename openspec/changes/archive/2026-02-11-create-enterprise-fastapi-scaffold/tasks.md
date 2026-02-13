## 1. 项目基础设施与配置

- [x] 1.1 创建完整的项目目录结构（app/ 及所有子包 __init__.py、tests/、alembic/、logs/）
- [x] 1.2 创建 requirements.txt 依赖清单（含所有核心依赖及版本范围）
- [x] 1.3 创建 .env.example 环境变量模板（分组注释：app/database/redis/jwt/cors/logging）
- [x] 1.4 创建 .gitignore（忽略 .env、logs/、__pycache__、*.pem、.venv 等）
- [x] 1.5 实现 app/config/settings.py — Pydantic BaseSettings 配置类（含所有配置分组、frozen=True、env_file 加载）
- [x] 1.6 实现 app/config/__init__.py — 导出 get_settings 依赖函数（@lru_cache 单例）

## 2. 工具层（utils）— 基础设施代码

- [x] 2.1 实现 app/utils/context.py — contextvars 定义（request_id_var、user_id_var）
- [x] 2.2 实现 app/utils/error_codes.py — 业务错误码常量类（SUCCESS=0、分段 1000-5999）
- [x] 2.3 实现 app/utils/exceptions.py — 自定义异常层次（AppException 基类、AuthenticationException、AuthorizationException、NotFoundException、ConflictException、ValidationException、InternalServerException）
- [x] 2.4 实现 app/utils/response.py — 统一响应构建器（success_response、error_response、paginated_response，含 request_id 自动注入）
- [x] 2.5 实现 app/utils/logging.py — Loguru 配置（console/file sinks、环境区分格式、contextvars 字段注入、标准库日志拦截）
- [x] 2.6 实现 app/utils/security.py — 密码工具（hash_password、verify_password 基于 bcrypt）和 JWT 工具（create_access_token、create_refresh_token、decode_token 基于 RS256 + PyJWT）

## 3. 数据库与缓存连接层

- [x] 3.1 实现 app/db/session.py — 异步引擎创建（create_async_engine + aiomysql）、async_sessionmaker 工厂、engine dispose 函数
- [x] 3.2 实现 app/dependencies/database.py — get_db 异步依赖（yield AsyncSession，自动 commit/rollback）
- [x] 3.3 实现 app/dependencies/redis.py — Redis 异步客户端初始化/关闭函数、get_redis 依赖
- [x] 3.4 实现 app/models/base.py — SQLAlchemy 2.0 DeclarativeBase 基类（含 id、created_at、updated_at、is_deleted 公共列）

## 4. 中间件层

- [x] 4.1 实现 app/middlewares/request_id.py — RequestIDMiddleware（UUID 生成/X-Request-ID 透传、contextvars 设置、响应头注入）
- [x] 4.2 实现 app/middlewares/request_logging.py — RequestLoggingMiddleware（请求/响应日志、耗时计算、慢请求告警）
- [x] 4.3 实现 app/middlewares/exception_capture.py — ExceptionCaptureMiddleware（最外层异常兜底，返回统一错误格式）
- [x] 4.4 实现 app/middlewares/__init__.py — register_middlewares 函数（按正确顺序注册所有中间件：Logging → RequestID → CORS → ExceptionCapture）

## 5. 全局异常处理器注册

- [x] 5.1 实现全局异常处理器注册函数（处理 AppException、RequestValidationError、HTTPException、通用 Exception），集成到 app 工厂

## 6. ORM 数据模型

- [x] 6.1 实现 app/models/user.py — User 模型（username、email、hashed_password、is_active、avatar，唯一约束）
- [x] 6.2 实现 app/models/role.py — Role 模型（name、display_name、description、is_builtin）和 user_roles 关联表
- [x] 6.3 实现 app/models/permission.py — Permission 模型（code、display_name、description）和 role_permissions 关联表
- [x] 6.4 实现 app/models/article.py — Article 模型（title、content、summary、author_id FK、status 枚举）
- [x] 6.5 实现 app/models/__init__.py — 统一导出所有模型（确保 Alembic autogenerate 可发现）

## 7. Pydantic v2 请求/响应 Schema

- [x] 7.1 实现 app/schemas/common.py — 通用响应模型（ResponseModel[T]、PaginatedData、PaginationParams）
- [x] 7.2 实现 app/schemas/auth.py — 认证相关 schema（LoginRequest、RegisterRequest、TokenResponse、RefreshRequest）
- [x] 7.3 实现 app/schemas/user.py — 用户相关 schema（UserResponse、UserUpdateRequest、PasswordChangeRequest）
- [x] 7.4 实现 app/schemas/role.py — 角色相关 schema（RoleCreate、RoleUpdate、RoleResponse、RoleWithPermissions）
- [x] 7.5 实现 app/schemas/permission.py — 权限相关 schema（PermissionCreate、PermissionResponse、PermissionAssign）
- [x] 7.6 实现 app/schemas/article.py — 文章相关 schema（ArticleCreate、ArticleUpdate、ArticleResponse、ArticleListQuery）

## 8. Repository 数据访问层

- [x] 8.1 实现 app/repositories/base.py — BaseRepository 泛型基类（get_by_id、get_list 分页、create、update、soft_delete，自动过滤 is_deleted）
- [x] 8.2 实现 app/repositories/user.py — UserRepository（get_by_username、get_by_email、get_with_roles_and_permissions）
- [x] 8.3 实现 app/repositories/role.py — RoleRepository（get_by_name、get_with_permissions、assign_permissions、remove_permissions）
- [x] 8.4 实现 app/repositories/permission.py — PermissionRepository（get_by_code、filter_by_resource）
- [x] 8.5 实现 app/repositories/article.py — ArticleRepository（filter_by_keyword、filter_by_author、get_with_author）

## 9. Service 业务逻辑层

- [x] 9.1 实现 app/services/auth.py — AuthService（register：校验唯一 + bcrypt 哈希 + 创建用户；login：验证凭证 + 生成双令牌；refresh：验证 refresh token + 轮转；logout：令牌加入 Redis 黑名单）
- [x] 9.2 实现 app/services/user.py — UserService（get_profile、update_profile、change_password、get_user_roles）
- [x] 9.3 实现 app/services/role.py — RoleService（CRUD、内置角色保护、权限分配/移除）
- [x] 9.4 实现 app/services/permission.py — PermissionService（CRUD、按资源筛选）
- [x] 9.5 实现 app/services/article.py — ArticleService（CRUD、作者权限校验、super_admin 绕过、分页筛选）

## 10. 认证与权限依赖

- [x] 10.1 实现 app/dependencies/auth.py — get_current_user 依赖（Bearer token 提取、RS256 解码验证、黑名单检查、用户查询注入）
- [x] 10.2 实现 app/dependencies/permission.py — require_permissions 依赖工厂（接受权限码列表、查询用户权限集合、super_admin 跳过、权限不足抛 AuthorizationException）

## 11. API 路由层

- [x] 11.1 实现 app/routes/auth.py — 认证路由（POST /register、POST /login、POST /refresh、POST /logout）
- [x] 11.2 实现 app/routes/user.py — 用户路由（GET /users/me、PUT /users/me、PUT /users/me/password、GET /users/{id}/roles、POST /users/{id}/roles、DELETE /users/{id}/roles）
- [x] 11.3 实现 app/routes/role.py — 角色路由（GET /roles、POST /roles、PUT /roles/{id}、DELETE /roles/{id}、POST /roles/{id}/permissions、DELETE /roles/{id}/permissions）
- [x] 11.4 实现 app/routes/permission.py — 权限路由（GET /permissions、POST /permissions）
- [x] 11.5 实现 app/routes/article.py — 文章路由（GET /articles、GET /articles/{id}、POST /articles、PUT /articles/{id}、DELETE /articles/{id}）
- [x] 11.6 实现 app/routes/__init__.py — register_routers 函数（统一注册所有路由，/api/v1 前缀）

## 12. 应用入口与生命周期

- [x] 12.1 实现 app/core/lifespan.py — lifespan 上下文管理器（startup：初始化 DB engine + Redis 连接 + 日志配置；shutdown：关闭 DB engine + Redis）
- [x] 12.2 实现 app/core/app_factory.py — create_app() 工厂函数（创建 FastAPI 实例、注册中间件、注册路由、注册异常处理器、配置 OpenAPI 文档）
- [x] 12.3 实现 main.py — 应用入口（调用 create_app()、uvicorn.run 启动）

## 13. 数据库迁移

- [x] 13.1 创建 alembic.ini 配置文件（异步 MySQL URL 引用、script_location 指向 alembic/）
- [x] 13.2 实现 alembic/env.py — 异步迁移环境（使用 async engine、导入所有 models 的 Base.metadata）
- [x] 13.3 生成初始迁移脚本（包含 users、roles、permissions、role_permissions、user_roles、articles 六张表）
- [x] 13.4 创建数据种子脚本（内置角色 super_admin/admin/user 和基础权限 seed）

## 14. 测试基础设施

- [x] 14.1 创建 tests/__init__.py、tests/unit/__init__.py、tests/integration/__init__.py
- [x] 14.2 创建 tests/conftest.py — pytest fixtures 骨架（异步测试客户端、测试数据库会话、mock Redis）

## 15. 文档与项目配置

- [x] 15.1 创建 README.md — 项目简介、技术栈、目录结构说明、快速启动指南、RSA 密钥生成命令、API 文档地址、扩展指南
- [x] 15.2 创建 .env.test — 测试环境配置文件模板