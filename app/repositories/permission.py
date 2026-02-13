"""
权限仓库 - 权限模型的数据访问层。

本模块提供权限相关的数据库操作，包括：
- 按权限代码查找权限
- 按资源类型筛选权限

这些操作用于权限管理和权限检查功能。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.permission import Permission
from app.repositories.base import BaseRepository

__all__ = ["PermissionRepository"]


class PermissionRepository(BaseRepository[Permission]):
    """
    权限仓库类。

    继承自 BaseRepository[Permission]，提供权限特有的数据访问方法。

    使用示例:
        repo = PermissionRepository(session)
        perm = await repo.get_by_code("article:create")
        perms = await repo.filter_by_resource("article")
    """

    def __init__(self, session: AsyncSession):
        """
        初始化权限仓库。

        Args:
            session: 异步数据库会话
        """
        super().__init__(Permission, session)

    async def get_by_code(self, code: str) -> Permission | None:
        """
        根据权限代码获取权限。

        Args:
            code: 权限代码（如 'article:create'）

        Returns:
            Permission | None: 找到返回权限实例，未找到返回 None
        """
        stmt = select(Permission).where(
            Permission.code == code,
            Permission.is_deleted == False  # noqa: E712
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def filter_by_resource(self, resource: str) -> list[Permission]:
        """
        按资源类型筛选权限。

        使用 LIKE 查询获取指定资源的所有权限。
        例如：resource="article" 会返回 article:create、article:read 等。

        Args:
            resource: 资源名称前缀（如 'article'、'user'）

        Returns:
            list[Permission]: 匹配的权限列表
        """
        stmt = select(Permission).where(
            Permission.code.like(f"{resource}:%"),
            Permission.is_deleted == False  # noqa: E712
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())