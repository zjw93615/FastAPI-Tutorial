"""
权限检查依赖模块。

本模块提供 RBAC（基于角色的访问控制）权限验证功能。

主要功能:
    - 声明式权限检查（在路由定义时声明所需权限）
    - 自动收集用户的所有权限（通过角色关联）
    - 超级管理员绕过所有权限检查

权限格式:
    - 采用 "resource:action" 格式（如 "article:create"）
    - resource: 资源类型（user, role, article 等）
    - action: 操作类型（create, read, update, delete 等）

使用方式:
    @router.post("/articles")
    async def create_article(
        user: User = Depends(require_permissions("article:create"))
    ):
        # 仅当用户拥有 article:create 权限时才能执行
        ...

    # 需要多个权限时:
    @router.put("/articles/{id}")
    async def update_article(
        user: User = Depends(require_permissions("article:read", "article:update"))
    ):
        # 用户必须同时拥有这两个权限
        ...
"""

from typing import Callable

from fastapi import Depends

from app.dependencies.auth import get_current_user
from app.models.user import User
from app.utils.error_codes import ErrorCode
from app.utils.exceptions import AuthorizationException

__all__ = ["require_permissions"]


def require_permissions(*required_permissions: str) -> Callable:
    """
    权限检查依赖工厂函数。

    创建一个依赖项，用于验证当前用户是否拥有指定的权限。
    超级管理员（super_admin 角色）自动绕过所有权限检查。

    参数:
        *required_permissions: 必需的权限代码，如 "article:create", "user:read"

    返回:
        Callable: 可用于 Depends() 的权限检查函数

    使用示例:
        @router.post("/articles")
        async def create_article(
            user: User = Depends(require_permissions("article:create"))
        ):
            # 用户必须拥有 article:create 权限才能访问
            ...

    权限检查逻辑:
        1. 首先验证用户身份（调用 get_current_user）
        2. 检查用户是否为超级管理员（super_admin 角色）
        3. 超级管理员直接放行，无需检查具体权限
        4. 普通用户需遍历其所有角色的权限
        5. 缺少任何必需权限则抛出 AuthorizationException
    """

    async def permission_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        """
        内部权限检查函数。

        验证当前用户是否满足权限要求。

        参数:
            current_user: 当前认证用户（由 get_current_user 注入）

        返回:
            User: 验证通过的用户对象

        异常:
            AuthorizationException: 缺少必需权限时抛出
        """
        # 检查是否为超级管理员 - 超管拥有所有权限
        is_super_admin = any(role.name == "super_admin" for role in current_user.roles)
        if is_super_admin:
            return current_user

        # 收集用户的所有权限代码
        # 遍历用户的所有角色，收集每个角色的权限
        user_permissions: set[str] = set()
        for role in current_user.roles:
            for permission in role.permissions:
                user_permissions.add(permission.code)

        # 检查是否拥有所有必需的权限
        missing_permissions = set(required_permissions) - user_permissions
        if missing_permissions:
            raise AuthorizationException(
                message=f"缺少必需权限: {', '.join(missing_permissions)}",
                code=ErrorCode.INSUFFICIENT_PERMISSIONS,
                details={"missing_permissions": list(missing_permissions)},
            )

        return current_user

    return permission_checker
