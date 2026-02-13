# FastAPI 企业级脚手架

<div align="center">

![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-00a393?style=flat&logo=fastapi)
![Python](https://img.shields.io/badge/Python-3.10+-3776ab?style=flat&logo=python)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red?style=flat)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

🚀 生产就绪的 FastAPI 脚手架，集成 JWT 认证、RBAC 权限控制和企业级架构

[功能特性](#-功能特性) • [快速开始](#-快速开始) • [项目架构](#-项目架构) • [API 文档](#-api-文档) • [扩展指南](#-扩展指南)

</div>

---

## 📋 功能特性

### 🔐 安全认证
- **JWT 认证** 使用 RS256 非对称加密算法
- **双令牌机制** 访问令牌 + 刷新令牌，支持令牌轮换
- **RBAC 权限控制** 基于角色的细粒度权限管理
- **令牌黑名单** 通过 Redis 实现令牌失效
- **Bcrypt 密码加密** 安全的密码哈希存储

### 🏗️ 分层架构
- **清晰的分层设计**: 路由层 → 服务层 → 仓库层 → 模型层
- **通用仓库模式** 支持软删除的泛型数据访问层
- **依赖注入** 使用 FastAPI 原生依赖注入实现关注点分离
- **异步 SQLAlchemy 2.0** 支持连接池的异步数据库操作
- **Pydantic V2** 配置管理和数据验证

### 📊 可观测性
- **结构化日志** 使用 Loguru（支持 JSON/文本格式）
- **请求追踪** 通过 ContextVars 实现请求 ID 贯穿全链路
- **业务错误码** 完整的错误码体系，支持国际化
- **健康检查端点** 数据库和 Redis 连接状态检查

### 🛠️ 开发体验
- **Alembic 迁移** 数据库版本管理
- **Pytest 测试** 预配置的测试框架和覆盖率报告
- **清晰的项目结构** 遵循最佳实践
- **完整类型注解** 全代码库类型提示

---

## 🚀 快速开始

### 环境要求
- Python 3.10+
- MySQL 8.0+ 或 PostgreSQL 13+
- Redis 6.0+

### 1. 克隆并安装

```bash
# 克隆仓库
git clone <repository-url>
cd fastapi-tutorial

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -e .
```

### 2. 生成 JWT 密钥

```bash
# 创建密钥目录
mkdir -p keys

# 生成 RSA 密钥对
openssl genrsa -out keys/private.pem 2048
openssl rsa -in keys/private.pem -pubout -out keys/public.pem
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，配置以下关键项:
# - DATABASE_URL: 数据库连接字符串
# - REDIS_URL: Redis 连接字符串
# - JWT_PRIVATE_KEY_PATH: 私钥路径
# - JWT_PUBLIC_KEY_PATH: 公钥路径
```

### 4. 初始化数据库

```bash
# 执行数据库迁移
alembic upgrade head

# 初始化种子数据（创建管理员用户）
python scripts/seed_db.py
```

**默认账号**: `admin` / `admin123`

⚠️ **警告**: 生产环境请立即修改默认密码！

### 5. 启动应用

```bash
# 开发模式
python main.py

# 生产模式（使用 Gunicorn）
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

访问 API: **http://localhost:8000**

交互式文档: **http://localhost:8000/docs**

---

## 📁 项目结构

```
fastapi-tutorial/
├── app/                         # 应用主目录
│   ├── config/                  # 配置模块
│   │   └── settings.py          # Pydantic 配置类
│   ├── core/                    # 核心模块
│   │   └── exception_handlers.py # 全局异常处理器
│   ├── db/                      # 数据库模块
│   │   └── session.py           # 异步会话管理
│   ├── models/                  # SQLAlchemy ORM 模型
│   │   ├── base.py              # 基础模型（时间戳、软删除）
│   │   ├── user.py              # 用户模型
│   │   ├── role.py              # 角色模型
│   │   ├── permission.py        # 权限模型
│   │   └── article.py           # 文章模型（示例）
│   ├── schemas/                 # Pydantic 请求/响应模式
│   │   ├── common.py            # 通用响应模式
│   │   ├── auth.py              # 认证相关模式
│   │   ├── user.py              # 用户相关模式
│   │   ├── role.py              # 角色相关模式
│   │   ├── permission.py        # 权限相关模式
│   │   └── article.py           # 文章相关模式
│   ├── repositories/            # 数据访问层（仓库模式）
│   │   ├── base.py              # 通用仓库基类
│   │   ├── user.py              # 用户仓库
│   │   ├── role.py              # 角色仓库
│   │   ├── permission.py        # 权限仓库
│   │   └── article.py           # 文章仓库
│   ├── services/                # 业务逻辑层
│   │   ├── auth.py              # 认证服务
│   │   ├── user.py              # 用户服务
│   │   ├── role.py              # 角色服务
│   │   ├── permission.py        # 权限服务
│   │   └── article.py           # 文章服务
│   ├── routes/                  # API 路由层
│   │   ├── auth.py              # 认证路由
│   │   ├── user.py              # 用户路由
│   │   ├── role.py              # 角色路由
│   │   ├── permission.py        # 权限路由
│   │   ├── article.py           # 文章路由
│   │   └── health.py            # 健康检查路由
│   ├── dependencies/            # FastAPI 依赖注入
│   │   ├── auth.py              # 认证依赖
│   │   ├── permission.py        # 权限检查依赖
│   │   ├── database.py          # 数据库会话依赖
│   │   └── redis.py             # Redis 依赖
│   ├── middlewares/             # 中间件
│   │   ├── request_id.py        # 请求 ID 中间件
│   │   ├── request_logging.py   # 请求日志中间件
│   │   └── exception_capture.py # 异常捕获中间件
│   ├── utils/                   # 工具模块
│   │   ├── context.py           # 上下文变量管理
│   │   ├── error_codes.py       # 业务错误码定义
│   │   ├── exceptions.py        # 自定义异常类
│   │   ├── logging.py           # Loguru 日志配置
│   │   ├── response.py          # 统一响应格式
│   │   └── security.py          # JWT 和密码工具
│   ├── factory.py               # 应用工厂函数
│   └── lifespan.py              # 生命周期管理
├── alembic/                     # 数据库迁移
│   ├── versions/                # 迁移版本文件
│   └── env.py                   # Alembic 环境配置
├── scripts/                     # 实用脚本
│   └── seed_db.py               # 数据库种子数据
├── tests/                       # 测试套件
│   ├── unit/                    # 单元测试
│   └── integration/             # 集成测试
├── logs/                        # 日志文件（自动创建）
├── keys/                        # JWT 密钥（已 gitignore）
├── alembic.ini                  # Alembic 配置
├── pyproject.toml               # 项目依赖配置
├── .env.example                 # 环境变量模板
└── main.py                      # 应用入口
```

---

## 🏛️ 项目架构

### 分层架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      客户端请求                              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  中间件层 (Middleware)                                       │
│  RequestID → Logging → CORS → ExceptionCapture              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  路由层 (Routes)                                             │
│  定义 API 端点，处理 HTTP 请求/响应                           │
│  职责: 参数验证、调用服务、返回响应                            │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  依赖注入层 (Dependencies)                                   │
│  认证、权限检查、数据库会话、Redis 连接                        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  服务层 (Services)                                           │
│  业务逻辑实现，编排多个仓库操作                               │
│  职责: 业务规则、事务管理、跨实体操作                          │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  仓库层 (Repositories)                                       │
│  数据访问抽象，封装 SQL 查询                                  │
│  职责: CRUD 操作、复杂查询、分页                              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│  模型层 (Models)                                             │
│  SQLAlchemy ORM 模型定义                                     │
│  职责: 表结构、字段约束、关联关系                              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      数据库 (MySQL/PostgreSQL)               │
└─────────────────────────────────────────────────────────────┘
```

### 请求处理流程

```
1. 客户端发起 HTTP 请求
   ↓
2. 请求 ID 中间件：生成唯一请求 ID，写入响应头
   ↓
3. 日志中间件：记录请求开始，计时
   ↓
4. 异常捕获中间件：捕获未处理异常
   ↓
5. 路由匹配：FastAPI 路由分发
   ↓
6. 依赖注入：
   - 验证 JWT 令牌
   - 检查用户权限
   - 获取数据库会话
   ↓
7. 路由处理函数：调用服务层
   ↓
8. 服务层：执行业务逻辑
   ↓
9. 仓库层：执行数据库操作
   ↓
10. 返回统一格式响应
```

### 核心设计模式

| 模式 | 应用位置 | 说明 |
|------|---------|------|
| **仓库模式** | `repositories/` | 抽象数据访问，支持软删除和分页 |
| **工厂模式** | `factory.py` | 应用实例创建，便于测试和扩展 |
| **依赖注入** | `dependencies/` | FastAPI 原生 DI，解耦组件 |
| **中间件模式** | `middlewares/` | 请求/响应处理管道 |
| **策略模式** | 认证服务 | 支持多种认证方式扩展 |

---

## 📡 API 文档

### 认证接口

#### 用户注册
```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "张三",
  "email": "zhangsan@example.com",
  "password": "SecurePass123"
}

响应:
{
  "code": 0,
  "message": "注册成功",
  "data": {
    "id": 1,
    "username": "张三",
    "email": "zhangsan@example.com"
  },
  "request_id": "abc123"
}
```

#### 用户登录
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "张三",
  "password": "SecurePass123"
}

响应:
{
  "code": 0,
  "message": "登录成功",
  "data": {
    "access_token": "eyJ0eXAi...",
    "refresh_token": "eyJ0eXAi...",
    "token_type": "Bearer",
    "expires_in": 1800
  },
  "request_id": "abc123"
}
```

#### 刷新令牌
```http
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJ0eXAi..."
}

响应:
{
  "code": 0,
  "message": "令牌刷新成功",
  "data": {
    "access_token": "eyJ0eXAi...",
    "refresh_token": "eyJ0eXAi...",
    "token_type": "Bearer"
  }
}
```

#### 退出登录
```http
POST /api/v1/auth/logout
Authorization: Bearer <access_token>

响应:
{
  "code": 0,
  "message": "退出成功"
}
```

### 受保护接口

以下接口需要在请求头中携带 `Authorization: Bearer <token>`

#### 用户管理
```http
GET    /api/v1/users              # 获取用户列表（需要 user:read 权限）
POST   /api/v1/users              # 创建用户（需要 user:create 权限）
GET    /api/v1/users/{id}         # 获取指定用户
PUT    /api/v1/users/{id}         # 更新用户
DELETE /api/v1/users/{id}         # 删除用户
POST   /api/v1/users/{id}/roles   # 分配角色
GET    /api/v1/users/me           # 获取当前用户信息
PUT    /api/v1/users/me/password  # 修改密码
```

#### 角色管理
```http
GET    /api/v1/roles              # 获取角色列表
POST   /api/v1/roles              # 创建角色（需要 role:create 权限）
GET    /api/v1/roles/{id}         # 获取指定角色
PUT    /api/v1/roles/{id}         # 更新角色
DELETE /api/v1/roles/{id}         # 删除角色
POST   /api/v1/roles/{id}/permissions  # 分配权限
```

#### 文章管理
```http
GET    /api/v1/articles           # 获取文章列表
POST   /api/v1/articles           # 创建文章（需要 article:create 权限）
GET    /api/v1/articles/{id}      # 获取指定文章
PUT    /api/v1/articles/{id}      # 更新文章（作者或管理员）
DELETE /api/v1/articles/{id}      # 删除文章（作者或管理员）
```

#### 健康检查
```http
GET /api/v1/health           # 基础健康检查
GET /api/v1/health/db        # 数据库连接检查
GET /api/v1/health/redis     # Redis 连接检查
GET /api/v1/health/all       # 完整系统检查
```

### 统一响应格式

**成功响应:**
```json
{
  "code": 0,
  "message": "操作成功",
  "data": { ... },
  "request_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**错误响应:**
```json
{
  "code": 40001,
  "message": "用户不存在",
  "data": null,
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "details": null
}
```

**分页响应:**
```json
{
  "code": 0,
  "message": "查询成功",
  "data": {
    "items": [...],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "has_next": true,
    "has_prev": false
  },
  "request_id": "abc123"
}
```

---

## 🔑 RBAC 权限系统

### 默认角色

| 角色 | 说明 | 权限范围 |
|------|------|---------|
| `super_admin` | 超级管理员 | 所有权限 |
| `user` | 普通用户 | `user:read`, `article:*` |

### 权限编码规范

权限采用 `资源:操作` 的命名格式：

| 资源 | 可用操作 |
|------|---------|
| `user` | `create`, `read`, `update`, `delete`, `assign_role` |
| `role` | `create`, `read`, `update`, `delete`, `assign_permission` |
| `permission` | `create`, `read`, `update`, `delete` |
| `article` | `create`, `read`, `update`, `delete` |

### 在路由中使用权限检查

```python
from app.dependencies.permission import require_permissions

@router.post("/articles")
async def create_article(
    data: ArticleCreate,
    current_user: User = Depends(require_permissions("article:create"))
):
    """
    创建文章。
    
    只有拥有 article:create 权限的用户才能访问此接口。
    """
    ...

# 多权限检查（需要同时拥有所有权限）
@router.post("/users/{user_id}/roles")
async def assign_roles(
    user_id: int,
    current_user: User = Depends(require_permissions("user:update", "role:assign"))
):
    ...
```

---

## 🔧 扩展指南

### 添加新的业务模块

以添加「评论」模块为例：

#### 1. 创建模型 (`app/models/comment.py`)

```python
"""评论模型定义。"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class Comment(BaseModel):
    """评论表。"""
    
    __tablename__ = "comments"
    
    content = Column(Text, nullable=False, comment="评论内容")
    article_id = Column(Integer, ForeignKey("articles.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 关联关系
    article = relationship("Article", back_populates="comments")
    author = relationship("User", back_populates="comments")
```

#### 2. 创建 Schema (`app/schemas/comment.py`)

```python
"""评论相关模式定义。"""

from datetime import datetime
from pydantic import BaseModel, Field


class CommentCreate(BaseModel):
    """创建评论请求模式。"""
    content: str = Field(..., min_length=1, max_length=1000)
    article_id: int


class CommentResponse(BaseModel):
    """评论响应模式。"""
    id: int
    content: str
    article_id: int
    user_id: int
    created_at: datetime
    
    model_config = {"from_attributes": True}
```

#### 3. 创建仓库 (`app/repositories/comment.py`)

```python
"""评论仓库类。"""

from app.models.comment import Comment
from app.repositories.base import BaseRepository


class CommentRepository(BaseRepository[Comment]):
    """评论数据访问仓库。"""
    
    def __init__(self, session):
        super().__init__(Comment, session)
    
    async def get_by_article(self, article_id: int):
        """获取文章的所有评论。"""
        return await self.get_multi(article_id=article_id)
```

#### 4. 创建服务 (`app/services/comment.py`)

```python
"""评论业务服务。"""

from app.repositories.comment import CommentRepository
from app.schemas.comment import CommentCreate


class CommentService:
    """评论业务逻辑服务。"""
    
    def __init__(self, repository: CommentRepository):
        self.repository = repository
    
    async def create_comment(self, data: CommentCreate, user_id: int):
        """创建评论。"""
        return await self.repository.create(
            content=data.content,
            article_id=data.article_id,
            user_id=user_id
        )
```

#### 5. 创建路由 (`app/routes/comment.py`)

```python
"""评论 API 路由。"""

from fastapi import APIRouter, Depends

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.schemas.comment import CommentCreate, CommentResponse
from app.services.comment import CommentService

router = APIRouter(prefix="/comments", tags=["评论管理"])


@router.post("", response_model=CommentResponse)
async def create_comment(
    data: CommentCreate,
    current_user = Depends(get_current_user),
    db = Depends(get_db)
):
    """创建评论。"""
    service = CommentService(CommentRepository(db))
    return await service.create_comment(data, current_user.id)
```

#### 6. 注册路由

在 `app/routes/__init__.py` 中添加：

```python
from app.routes.comment import router as comment_router

api_router.include_router(comment_router)
```

#### 7. 创建数据库迁移

```bash
alembic revision --autogenerate -m "add comments table"
alembic upgrade head
```

---

## 🧪 测试指南

```bash
# 运行所有测试
pytest

# 运行并显示覆盖率
pytest --cov=app --cov-report=html

# 仅运行单元测试
pytest tests/unit

# 仅运行集成测试
pytest tests/integration

# 运行特定测试文件
pytest tests/unit/test_auth.py -v
```

---

## 📝 数据库迁移

```bash
# 创建新迁移
alembic revision --autogenerate -m "描述变更内容"

# 升级到最新版本
alembic upgrade head

# 回滚一个版本
alembic downgrade -1

# 查看当前版本
alembic current

# 查看迁移历史
alembic history
```

---

## ⚙️ 配置说明

### 主要环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `DATABASE_URL` | 数据库连接字符串 | - |
| `REDIS_URL` | Redis 连接字符串 | `redis://localhost:6379/0` |
| `JWT_ALGORITHM` | JWT 签名算法 | `RS256` |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | 访问令牌有效期（分钟） | `30` |
| `JWT_REFRESH_TOKEN_EXPIRE_DAYS` | 刷新令牌有效期（天） | `7` |
| `LOG_LEVEL` | 日志级别 | `INFO` |
| `DEBUG` | 调试模式 | `false` |

完整配置请参考 `.env.example` 文件。

---

## 📚 相关资源

- [FastAPI 官方文档](https://fastapi.tiangolo.com/zh/)
- [SQLAlchemy 2.0 文档](https://docs.sqlalchemy.org/en/20/)
- [Pydantic V2 文档](https://docs.pydantic.dev/latest/)
- [Alembic 文档](https://alembic.sqlalchemy.org/)
- [Loguru 文档](https://loguru.readthedocs.io/)

---

## 📄 开源协议

本项目采用 MIT 协议开源。

---

## 🤝 贡献指南

欢迎提交 Pull Request！在提交之前，请确保：

1. 代码通过所有测试
2. 新功能包含测试用例
3. 遵循现有代码风格
4. 更新相关文档

---

<div align="center">

**使用 FastAPI 用心构建 ❤️**

</div>
