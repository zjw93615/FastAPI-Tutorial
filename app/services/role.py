"""
角色服务 - RBAC 角色管理业务逻辑。

本模块处理角色的 CRUD 操作和权限分配，包括：
- 角色的增删改查
- 角色权限的分配和移除
- 内置角色的保护机制

设计说明：
    - 内置角色（is_builtin=True）不可修改或删除
    - 角色名称全局唯一
    - 支持为角色批量分配/移除权限
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.role import Role
from app.repositories.role import RoleRepository
from app.schemas.role import RoleCreate, RoleUpdate
from app.utils.error_codes import ErrorCode
from app.utils.exceptions import ConflictException, NotFoundException, ValidationException

__all__ = ["RoleService"]


class RoleService:
    """
    角色服务类。

    处理角色管理和权限分配的业务逻辑。
    保护内置角色不被修改或删除。

    Attributes:
        session: 数据库会话
        role_repo: 角色仓库

    使用示例:
        service = RoleService(session)
        role = await service.create_role(create_request)
        await service.assign_permissions(role_id, [1, 2, 3])
    """

    def __init__(self, session: AsyncSession):
        """
        初始化角色服务。

        Args:
            session: 异步数据库会话
        """
        self.session = session
        self.role_repo = RoleRepository(session)

    async def get_role(self, role_id: int) -> Role:
        """
        获取角色详情。

        返回角色及其权限列表。

        Args:
            role_id: 角色 ID

        Returns:
            Role: 包含权限信息的角色实例

        Raises:
            NotFoundException: 角色不存在
        """
        role = await self.role_repo.get_with_permissions(role_id)
        if not role:
            raise NotFoundException(
                message="角色不存在",
                code=ErrorCode.ROLE_NOT_FOUND,
            )
        return role

    async def list_roles(self, page: int = 1, page_size: int = 20) -> tuple[list[Role], int]:
        """
        获取角色列表。

        Args:
            page: 页码
            page_size: 每页数量

        Returns:
            tuple[list[Role], int]: 角色列表和总数
        """
        return await self.role_repo.get_list(page=page, page_size=page_size)

    async def create_role(self, request: RoleCreate) -> Role:
        """
        创建新角色。

        Args:
            request: 角色创建请求

        Returns:
            Role: 创建的角色实例

        Raises:
            ConflictException: 角色名已存在
        """
        # 检查角色名唯一性
        existing = await self.role_repo.get_by_name(request.name)
        if existing:
            raise ConflictException(
                message="角色名已存在",
                code=ErrorCode.ROLE_ALREADY_EXISTS,
            )

        role = await self.role_repo.create(**request.model_dump())
        await self.session.commit()
        return role

    async def update_role(self, role_id: int, request: RoleUpdate) -> Role:
        """
        更新角色信息。

        内置角色不可修改。

        Args:
            role_id: 角色 ID
            request: 更新请求数据

        Returns:
            Role: 更新后的角色实例

        Raises:
            NotFoundException: 角色不存在
            ValidationException: 内置角色不可修改
        """
        role = await self.role_repo.get_by_id(role_id)
        if not role:
            raise NotFoundException(
                message="角色不存在",
                code=ErrorCode.ROLE_NOT_FOUND,
            )

        # 保护内置角色
        if role.is_builtin:
            raise ValidationException(
                message="内置角色不可修改",
                code=ErrorCode.BUILTIN_ROLE_IMMUTABLE,
            )

        update_data = request.model_dump(exclude_unset=True)
        updated_role = await self.role_repo.update(role, **update_data)
        await self.session.commit()
        return updated_role

    async def delete_role(self, role_id: int) -> None:
        """
        删除角色（软删除）。

        内置角色不可删除。

        Args:
            role_id: 角色 ID

        Raises:
            NotFoundException: 角色不存在
            ValidationException: 内置角色不可删除
        """
        role = await self.role_repo.get_by_id(role_id)
        if not role:
            raise NotFoundException(
                message="角色不存在",
                code=ErrorCode.ROLE_NOT_FOUND,
            )

        if role.is_builtin:
            raise ValidationException(
                message="内置角色不可删除",
                code=ErrorCode.BUILTIN_ROLE_IMMUTABLE,
            )

        await self.role_repo.soft_delete(role)
        await self.session.commit()

    async def assign_permissions(self, role_id: int, permission_ids: list[int]) -> Role:
        """
        为角色分配权限。

        Args:
            role_id: 角色 ID
            permission_ids: 要分配的权限 ID 列表

        Returns:
            Role: 更新后的角色（包含权限列表）

        Raises:
            NotFoundException: 角色不存在
        """
        role = await self.role_repo.get_by_id(role_id)
        if not role:
            raise NotFoundException(
                message="角色不存在",
                code=ErrorCode.ROLE_NOT_FOUND,
            )

        await self.role_repo.assign_permissions(role, permission_ids)
        await self.session.commit()
        return await self.role_repo.get_with_permissions(role_id)

    async def remove_permissions(self, role_id: int, permission_ids: list[int]) -> Role:
        """
        从角色移除权限。

        Args:
            role_id: 角色 ID
            permission_ids: 要移除的权限 ID 列表

        Returns:
            Role: 更新后的角色（包含权限列表）

        Raises:
            NotFoundException: 角色不存在
        """
        role = await self.role_repo.get_by_id(role_id)
        if not role:
            raise NotFoundException(
                message="角色不存在",
                code=ErrorCode.ROLE_NOT_FOUND,
            )

        await self.role_repo.remove_permissions(role, permission_ids)
        await self.session.commit()
        return await self.role_repo.get_with_permissions(role_id)
