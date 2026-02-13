"""
路由层（Route Layer）模块。

本包包含所有 API 路由的定义，负责处理 HTTP 请求和响应。

模块组成:
    - auth: 认证路由（注册、登录、令牌刷新、登出）
    - user: 用户管理路由（用户 CRUD、角色分配）
    - role: 角色管理路由（角色 CRUD、权限分配）
    - permission: 权限管理路由（权限 CRUD）
    - article: 文章管理路由（文章 CRUD）
    - health: 健康检查路由（系统状态监控）

路由注册流程:
    1. 各模块定义 router = APIRouter(prefix=..., tags=[...])
    2. 在 app/factory.py 中调用 app.include_router() 注册到应用
    3. 可配置 API 版本前缀（如 /api/v1）

设计原则:
    - 路由层仅负责 HTTP 交互，不包含业务逻辑
    - 请求验证通过 Pydantic Schema 自动完成
    - 权限验证通过 Depends(require_permissions()) 声明
    - 业务逻辑委托给服务层处理
"""

from app.routes import article, auth, health, permission, role, user

__all__ = ["auth", "user", "role", "permission", "article", "health"]