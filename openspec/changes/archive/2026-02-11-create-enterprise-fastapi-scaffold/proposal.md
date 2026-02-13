## Why

当前项目缺少一个标准化、可复用的企业级后端脚手架。团队在启动新项目时需要重复搭建认证、权限、日志、异常处理等基础设施，导致开发效率低下且各项目风格不统一。需要基于 FastAPI 构建一套符合企业最佳实践的后端脚手架，统一技术栈（Python 3.10+ / FastAPI 0.100+ / SQLAlchemy 2.0 异步 / MySQL 8.0 / Redis），实现开箱即用的用户认证、RBAC 权限控制和业务模块示例，为后续所有后端项目提供标准化起点。

## What Changes

- 搭建完整的 FastAPI 项目目录结构，采用企业级分层架构（routes → services → repositories → models）
- 引入 SQLAlchemy 2.0 异步 ORM，配合 MySQL 8.0 作为生产数据库
- 引入 Redis 异步客户端作为缓存层
- 实现 JWT 认证体系（RS256 非对称加密，支持 access/refresh 双令牌）
- 实现 RBAC 权限控制（角色-权限-资源三级映射，接口/资源级鉴权）
- 实现用户模块（注册、登录、信息修改、令牌刷新、注销）
- 实现文章模块（CRUD、分页、筛选、基于角色的发布/编辑权限控制）
- 构建统一响应格式（code/message/data/request_id）
- 构建全局异常处理（自定义异常类 + 异常处理器）
- 构建标准化日志系统（分级日志，包含 request_id/user_id/接口路径）
- 构建中间件层（请求日志、CORS 跨域、异常捕获）
- 实现多环境配置隔离（dev/prod/test）
- 提供启动脚本、依赖清单（requirements.txt）和架构说明文档

## Capabilities

### New Capabilities

- `project-structure`: 项目目录结构与分层架构规范，定义 routes/services/repositories/models/dependencies/config/utils/middlewares 各层职责与约束
- `database`: 异步数据库连接管理（SQLAlchemy 2.0 async + MySQL 8.0），会话生命周期、连接池配置、迁移策略
- `cache`: Redis 异步缓存层，连接管理、缓存策略、键命名规范
- `user-auth`: 用户认证体系，包括用户注册/登录（bcrypt 密码加密）、JWT 令牌签发与验证（RS256 非对称加密）、access/refresh 双令牌机制、令牌刷新、注销（令牌黑名单）
- `rbac`: 基于角色的权限控制，角色管理（CRUD）、权限管理（接口/资源级）、用户-角色绑定、权限校验依赖注入
- `article-management`: 文章业务模块，CRUD 操作、分页与筛选、基于 RBAC 的发布/编辑权限控制（管理员可发布/修改，普通用户仅查看）
- `api-response`: 统一 API 响应格式（code/message/data/request_id）、标准化错误码体系
- `exception-handling`: 全局异常处理，自定义异常类层次、异常处理器、与统一响应格式集成
- `logging`: 标准化日志系统，分级日志（DEBUG/INFO/WARN/ERROR）、结构化字段（request_id/user_id/接口路径）、日志配置
- `middleware`: 中间件层，请求日志中间件、CORS 跨域中间件、异常捕获中间件、request_id 注入
- `config-management`: 多环境配置管理（dev/prod/test），环境变量驱动、配置分层与覆盖策略

### Modified Capabilities

（无现有能力需要修改，这是全新项目脚手架）

## Impact

- **新增代码**: 整个项目骨架代码，预计 40+ 个源文件
- **依赖引入**: FastAPI、Uvicorn、SQLAlchemy[asyncio]、aiomysql、redis[hiredis]、PyJWT、cryptography、bcrypt、Pydantic v2、python-dotenv、loguru 等
- **基础设施需求**: MySQL 8.0 数据库实例、Redis 服务实例
- **API 端点**: 用户相关（5+）、权限相关（8+）、文章相关（5+）
- **配置文件**: .env 模板、多环境配置、requirements.txt、README.md
- **测试目录**: 预留 tests/ 目录结构（单元测试 + 集成测试），但本阶段不包含测试用例编写
