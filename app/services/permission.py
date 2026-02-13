"""
权限服务 - 权限定义管理业务逻辑。

本模块处理权限的 CRUD 操作，包括：
- 权限的创建和查询
- 按资源类型筛选权限

权限说明：
    - 权限代码格式为 "resource:action"（如 article:create）
    - 权限代码全局唯一
    - 权限通过角色分配给用户
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.permission import Permission
from app.repositories.permission import PermissionRepository
from app.schemas.permission import PermissionCreate
from app.utils.error_codes import ErrorCode
from app.utils.exceptions import ConflictException, NotFoundException

__all__ = ["PermissionService"]


class PermissionService:
    """
    权限服务类。

    处理权限定义的管理操作。
    权限是 RBAC 系统中最小的授权单元。

    Attributes:
        session: 数据库会话
        perm_repo: 权限仓库

    使用示例:
        service = PermissionService(session)
        perms = await service.filter_by_resource("article")
    """

    def __init__(self, session: AsyncSession):
        """
        初始化权限服务。

        Args:
            session: 异步数据库会话
        """
        self.session = session
        self.perm_repo = PermissionRepository(session)

    async def get_permission(self, perm_id: int) -> Permission:
        """
        获取权限详情。

        Args:
            perm_id: 权限 ID

        Returns:
            Permission: 权限实例

        Raises:
            NotFoundException: 权限不存在
        """
        perm = await self.perm_repo.get_by_id(perm_id)
        if not perm:
            raise NotFoundException(
                message="权限不存在",
                code=ErrorCode.PERMISSION_NOT_FOUND,
            )
        return perm

    async def list_permissions(self, page: int = 1, page_size: int = 100) -> tuple[list[Permission], int]:
        """
        获取权限列表。

        Args:
            page: 页码
            page_size: 每页数量（默认100，因为权限通常较少）

        Returns:
            tuple[list[Permission], int]: 权限列表和总数
        """
        return await self.perm_repo.get_list(page=page, page_size=page_size)

    async def create_permission(self, request: PermissionCreate) -> Permission:
        """
        创建新权限。

        Args:
            request: 权限创建请求

        Returns:
            Permission: 创建的权限实例

        Raises:
            ConflictException: 权限代码已存在
        """
        # 检查权限代码唯一性
        existing = await self.perm_repo.get_by_code(request.code)
        if existing:
            raise ConflictException(
                message="权限代码已存在",
                code=ErrorCode.PERMISSION_ALREADY_EXISTS,
            )

        perm = await self.perm_repo.create(**request.model_dump())
        await self.session.commit()
        return perm

    async def filter_by_resource(self, resource: str) -> list[Permission]:
        """
        按资源类型筛选权限。

        返回指定资源的所有权限（如 article:create, article:read 等）。

        Args:
            resource: 资源名称（如 "article"、"user"）

        Returns:
            list[Permission]: 匹配的权限列表
        """
        return await self.perm_repo.filter_by_resource(resource)