"""角色仓库 - 角色模型的数据访问层。

本模块提供角色相关的数据库操作，包括：
- 按角色名查找角色
- 获取角色及其权限信息
- 为角色分配/移除权限

这些操作是 RBAC 权限管理系统的核心组成部分。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.permission import Permission
from app.models.role import Role
from app.repositories.base import BaseRepository

__all__ = ["RoleRepository"]


class RoleRepository(BaseRepository[Role]):
    """
    角色仓库类。

    继承自 BaseRepository[Role]，提供角色特有的数据访问方法。
    主要用于角色管理和权限分配功能。

    使用示例:
        repo = RoleRepository(session)
        role = await repo.get_by_name("admin")
        await repo.assign_permissions(role, [1, 2, 3])
    """

    def __init__(self, session: AsyncSession):
        """
        初始化角色仓库。

        Args:
            session: 异步数据库会话
        """
        super().__init__(Role, session)

    async def get_by_name(self, name: str) -> Role | None:
        """
        根据角色名获取角色。

        Args:
            name: 角色标识符（如 'admin'、'user'）

        Returns:
            Role | None: 找到返回角色实例，未找到返回 None
        """
        stmt = select(Role).where(
            Role.name == name,
            Role.is_deleted == False  # noqa: E712
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_permissions(self, role_id: int) -> Role | None:
        """
        获取角色及其权限列表（预加载）。

        使用 selectinload 预加载权限，避免后续访问时的额外查询。

        Args:
            role_id: 角色 ID

        Returns:
            Role | None: 包含权限信息的角色实例
        """
        stmt = (
            select(Role)
            .where(Role.id == role_id, Role.is_deleted == False)  # noqa: E712
            .options(selectinload(Role.permissions))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def assign_permissions(self, role: Role, permission_ids: list[int]) -> None:
        """
        为角色分配权限。

        将指定的权限添加到角色的权限列表中。
        已存在的权限不会重复添加。

        Args:
            role: 角色实例
            permission_ids: 要分配的权限 ID 列表
        """
        # 查询要分配的权限
        stmt = select(Permission).where(
            Permission.id.in_(permission_ids),
            Permission.is_deleted == False  # noqa: E712
        )
        result = await self.session.execute(stmt)
        permissions = result.scalars().all()

        # 添加权限到角色
        role.permissions.extend(permissions)
        await self.session.flush()

    async def remove_permissions(self, role: Role, permission_ids: list[int]) -> None:
        """
        从角色移除权限。

        从角色的权限列表中移除指定的权限。

        Args:
            role: 角色实例
            permission_ids: 要移除的权限 ID 列表
        """
        # 过滤掉要移除的权限
        role.permissions = [
            p for p in role.permissions if p.id not in permission_ids
        ]
        await self.session.flush()