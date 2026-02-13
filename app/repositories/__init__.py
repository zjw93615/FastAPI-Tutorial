"""
仓库层（Repository Layer）模块。

本包包含所有数据库访问层的实现，遵循仓库模式（Repository Pattern）。

模块组成:
    - base: 通用仓库基类，提供标准 CRUD 操作
    - user: 用户仓库，用户认证和权限相关查询
    - role: 角色仓库，RBAC 角色管理
    - permission: 权限仓库，权限定义管理
    - article: 文章仓库，内容管理业务

使用说明:
    仓库通过依赖注入获取，不应直接实例化:

    from app.dependencies.db import get_db

    @router.get("/users/{user_id}")
    async def get_user(
        user_id: int,
        db: AsyncSession = Depends(get_db)
    ):
        repo = UserRepository(db)
        user = await repo.get_by_id(user_id)
        ...
"""

from app.repositories.base import BaseRepository
from app.repositories.user import UserRepository
from app.repositories.role import RoleRepository
from app.repositories.permission import PermissionRepository
from app.repositories.article import ArticleRepository

__all__ = [
    "BaseRepository",
    "UserRepository",
    "RoleRepository",
    "PermissionRepository",
    "ArticleRepository",
]
