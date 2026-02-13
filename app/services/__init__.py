"""
服务层（Service Layer）模块。

本包包含所有业务逻辑的实现，是应用的核心处理层。

模块组成:
    - auth: 认证服务（注册、登录、令牌刷新、登出）
    - user: 用户服务（个人资料管理、密码修改）
    - article: 文章服务（CRUD + 作者权限验证）
    - role: 角色服务（RBAC 角色管理）
    - permission: 权限服务（权限定义管理）

设计原则:
    - 服务层封装业务逻辑，不直接暴露数据访问细节
    - 服务通过仓库访问数据，不直接操作 ORM 模型
    - 事务由服务层控制（调用 session.commit）
    - 服务之间可以相互调用，但应避免循环依赖

使用说明:
    服务在路由处理函数中实例化:

    @router.post("/login")
    async def login(
        request: LoginRequest,
        db: AsyncSession = Depends(get_db),
        redis: Redis = Depends(get_redis)
    ):
        service = AuthService(db, redis)
        return await service.login(request)
"""

from app.services.auth import AuthService
from app.services.user import UserService
from app.services.article import ArticleService
from app.services.role import RoleService
from app.services.permission import PermissionService

__all__ = [
    "AuthService",
    "UserService",
    "ArticleService",
    "RoleService",
    "PermissionService",
]
