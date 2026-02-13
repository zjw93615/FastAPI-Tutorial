"""
认证依赖模块。

本模块提供用于路由保护的认证依赖项，实现 JWT 令牌的验证和用户身份解析。

主要功能:
    - 从 Authorization 请求头提取 Bearer Token
    - 验证 JWT 令牌的签名和有效期
    - 检查令牌是否在黑名单中（已登出）
    - 加载并返回当前登录用户（含角色和权限）

使用方式:
    在需要认证的路由中使用 Depends() 注入:

    @router.get("/profile")
    async def get_profile(
        current_user: User = Depends(get_current_user)
    ):
        return current_user

安全机制:
    - 使用 RS256 非对称算法验证 JWT 签名
    - 检查令牌类型必须为 "access"
    - 通过 Redis 黑名单检测已撤销的令牌
    - 验证用户存在且处于激活状态
"""

import jwt
from fastapi import Depends, Header
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.dependencies.database import get_db
from app.dependencies.redis import get_redis
from app.models.user import User
from app.repositories.user import UserRepository
from app.utils.context import user_id_var
from app.utils.error_codes import ErrorCode
from app.utils.exceptions import AuthenticationException
from app.utils.security import decode_token

__all__ = ["get_current_user"]


async def get_current_user(
    authorization: str = Header(..., description="Bearer token"),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
) -> User:
    """
    获取当前认证用户的依赖项。

    从 JWT 令牌中解析用户身份，验证令牌有效性，并返回完整的用户对象。

    参数:
        authorization: Authorization 请求头，格式为 "Bearer <token>"
        db: 数据库会话（自动注入）
        redis: Redis 客户端（自动注入）

    返回:
        User: 当前登录用户对象（预加载了 roles 和 permissions）

    异常:
        AuthenticationException: 
            - TOKEN_INVALID: 令牌格式错误、签名无效或类型错误
            - TOKEN_EXPIRED: 令牌已过期
            - USER_NOT_FOUND: 用户不存在
            - USER_INACTIVE: 用户账号已禁用

    处理流程:
        1. 解析 Authorization 头，提取 Bearer Token
        2. 使用公钥验证 JWT 签名
        3. 检查令牌类型是否为 "access"
        4. 查询 Redis 黑名单确认令牌未被撤销
        5. 从数据库加载用户及其角色权限
        6. 验证用户存在且处于激活状态
        7. 将用户 ID 存入上下文变量（用于审计日志）
    """
    settings = get_settings()

    # 步骤1: 验证 Authorization 头格式并提取令牌
    if not authorization.startswith("Bearer "):
        raise AuthenticationException(
            message="无效的授权头格式，应为 'Bearer <token>'",
            code=ErrorCode.TOKEN_INVALID,
        )

    access_token = authorization.replace("Bearer ", "", 1)

    try:
        # 步骤2: 解码并验证 JWT 令牌
        payload = decode_token(
            access_token,
            settings.jwt_public_key,
            settings.jwt_algorithm,
        )

        # 步骤3: 验证令牌类型
        if payload.get("type") != "access":
            raise AuthenticationException(
                message="无效的令牌类型，需要 access token",
                code=ErrorCode.TOKEN_INVALID,
            )

        user_id = int(payload["sub"])

        # 步骤4: 检查令牌是否在黑名单中
        is_blacklisted = await redis.get(f"blacklist:access:{access_token}")
        if is_blacklisted:
            raise AuthenticationException(
                message="令牌已被撤销",
                code=ErrorCode.TOKEN_INVALID,
            )

        # 步骤5: 从数据库获取用户（含角色和权限）
        user_repo = UserRepository(db)
        user = await user_repo.get_with_roles_and_permissions(user_id)

        # 步骤6: 验证用户状态
        if not user:
            raise AuthenticationException(
                message="用户不存在",
                code=ErrorCode.USER_NOT_FOUND,
            )

        if not user.is_active:
            raise AuthenticationException(
                message="用户账号已禁用",
                code=ErrorCode.USER_INACTIVE,
            )

        # 步骤7: 存储用户ID到上下文（用于日志和审计）
        user_id_var.set(user_id)

        return user

    except jwt.ExpiredSignatureError:
        # JWT 库抛出的过期异常
        raise AuthenticationException(
            message="令牌已过期",
            code=ErrorCode.TOKEN_EXPIRED,
        )
    except jwt.InvalidTokenError:
        # JWT 库抛出的其他验证异常
        raise AuthenticationException(
            message="无效的令牌",
            code=ErrorCode.TOKEN_INVALID,
        )