"""
用户服务 - 用户资料和账户管理业务逻辑。

本模块处理用户个人资料相关的业务操作，包括：
- 获取用户信息
- 更新用户资料
- 修改密码
- 获取用户角色权限

这些操作主要用于用户中心功能，与认证服务分离以保持职责单一。
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import PasswordChangeRequest, UserUpdateRequest
from app.utils.error_codes import ErrorCode
from app.utils.exceptions import AuthenticationException, ConflictException, NotFoundException
from app.utils.security import hash_password, verify_password

__all__ = ["UserService"]


class UserService:
    """
    用户服务类。

    处理用户资料查看、更新和密码修改等操作。
    与 AuthService 分离，专注于用户账户管理功能。

    Attributes:
        session: 数据库会话
        user_repo: 用户仓库

    使用示例:
        service = UserService(session)
        user = await service.get_profile(user_id)
        await service.change_password(user_id, password_request)
    """

    def __init__(self, session: AsyncSession):
        """
        初始化用户服务。

        Args:
            session: 异步数据库会话
        """
        self.session = session
        self.user_repo = UserRepository(session)

    async def get_profile(self, user_id: int) -> User:
        """
        获取用户资料。

        Args:
            user_id: 用户 ID

        Returns:
            User: 用户实例

        Raises:
            NotFoundException: 用户不存在
        """
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException(
                message="用户不存在",
                code=ErrorCode.USER_NOT_FOUND,
            )
        return user

    async def update_profile(self, user_id: int, request: UserUpdateRequest) -> User:
        """
        更新用户资料。

        支持更新邮箱、头像等可修改字段。
        邮箱更新时会验证唯一性。

        Args:
            user_id: 用户 ID
            request: 更新请求数据

        Returns:
            User: 更新后的用户实例

        Raises:
            NotFoundException: 用户不存在
            ConflictException: 邮箱已被其他用户使用
        """
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException(
                message="用户不存在",
                code=ErrorCode.USER_NOT_FOUND,
            )

        # 如果要更改邮箱，检查新邮箱是否已被使用
        if request.email and request.email != user.email:
            existing = await self.user_repo.get_by_email(request.email)
            if existing:
                raise ConflictException(
                    message="邮箱已被使用",
                    code=ErrorCode.EMAIL_TAKEN,
                )

        # 只更新提供的字段
        update_data = request.model_dump(exclude_unset=True)
        updated_user = await self.user_repo.update(user, **update_data)
        await self.session.commit()

        return updated_user

    async def change_password(self, user_id: int, request: PasswordChangeRequest) -> None:
        """
        修改用户密码。

        需要提供旧密码进行验证，验证通过后更新为新密码。

        Args:
            user_id: 用户 ID
            request: 密码修改请求，包含旧密码和新密码

        Raises:
            NotFoundException: 用户不存在
            AuthenticationException: 旧密码验证失败
        """
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException(
                message="用户不存在",
                code=ErrorCode.USER_NOT_FOUND,
            )

        # 验证旧密码
        if not verify_password(request.old_password, user.hashed_password):
            raise AuthenticationException(
                message="原密码错误",
                code=ErrorCode.OLD_PASSWORD_INCORRECT,
            )

        # 加密并更新新密码
        new_hashed = hash_password(request.new_password)
        await self.user_repo.update(user, hashed_password=new_hashed)
        await self.session.commit()

    async def get_user_roles(self, user_id: int) -> User:
        """
        获取用户的角色和权限信息。

        预加载用户的所有角色及每个角色的权限列表。
        用于权限检查和用户权限展示。

        Args:
            user_id: 用户 ID

        Returns:
            User: 包含角色和权限信息的用户实例

        Raises:
            NotFoundException: 用户不存在
        """
        user = await self.user_repo.get_with_roles_and_permissions(user_id)
        if not user:
            raise NotFoundException(
                message="用户不存在",
                code=ErrorCode.USER_NOT_FOUND,
            )
        return user
