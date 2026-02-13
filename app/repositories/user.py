"""
用户仓库 - 用户模型的数据访问层。

本模块提供用户相关的数据库操作，包括：
- 按用户名/邮箱查找用户
- 获取用户及其角色和权限信息

这些查询方法是认证和授权系统的基础，在登录验证、
权限检查等场景中被广泛使用。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.user import User
from app.models.role import Role
from app.repositories.base import BaseRepository

__all__ = ["UserRepository"]


class UserRepository(BaseRepository[User]):
    """
    用户仓库类。

    继承自 BaseRepository[User]，自动获得通用的 CRUD 操作。
    提供用户特有的查询方法，如按用户名查找、加载角色权限等。

    Attributes:
        model: User 模型类（由父类管理）
        session: 异步数据库会话（由父类管理）

    使用示例:
        repo = UserRepository(session)

        # 按用户名查找
        user = await repo.get_by_username("john")

        # 获取用户及其角色权限
        user = await repo.get_with_roles_and_permissions(user_id)
    """

    def __init__(self, session: AsyncSession):
        """
        初始化用户仓库。

        Args:
            session: 异步数据库会话
        """
        super().__init__(User, session)

    async def get_by_username(self, username: str) -> User | None:
        """
        根据用户名获取用户。

        用于登录认证场景，查找指定用户名的账户。

        Args:
            username: 用户名

        Returns:
            User | None: 找到返回用户实例，未找到返回 None
        """
        stmt = select(User).where(
            User.username == username,
            User.is_deleted == False  # noqa: E712 排除软删除的用户
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        """
        根据邮箱获取用户。

        用于注册验重或密码重置等场景。

        Args:
            email: 电子邮箱地址

        Returns:
            User | None: 找到返回用户实例，未找到返回 None
        """
        stmt = select(User).where(
            User.email == email,
            User.is_deleted == False  # noqa: E712 排除软删除的用户
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_with_roles_and_permissions(self, user_id: int) -> User | None:
        """
        获取用户及其角色和权限信息（预加载）。

        使用 selectinload 策略预加载用户的角色和权限，避免 N+1 查询问题。
        这个方法用于需要检查用户权限的场景。

        Args:
            user_id: 用户 ID

        Returns:
            User | None: 包含角色和权限信息的用户实例，未找到返回 None

        加载策略说明:
            selectinload: 使用单独的 SELECT IN 查询加载关联对象
            这比 joinedload 在多对多关系中更高效，避免了笛卡尔积问题
        """
        stmt = (
            select(User)
            .where(
                User.id == user_id,
                User.is_deleted == False  # noqa: E712
            )
            .options(
                # 预加载用户的角色，并进一步预加载每个角色的权限
                selectinload(User.roles).selectinload(Role.permissions)
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()