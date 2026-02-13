"""
认证服务 - 用户身份验证业务逻辑。

本模块处理所有与用户认证相关的业务逻辑，包括：
1. 用户注册：验证唯一性、密码加密、创建账户
2. 用户登录：凭证验证、JWT 令牌生成
3. 令牌刷新：使用 Refresh Token 换取新的 Access Token
4. 用户登出：将令牌加入黑名单

安全设计：
    - 使用 RS256 非对称加密算法签发 JWT
    - Access Token 短期有效（默认30分钟）
    - Refresh Token 长期有效（默认7天）
    - 令牌黑名单存储在 Redis 中
    - 密码使用 bcrypt 加密存储

业务流程：
    注册 -> 用户名/邮箱验重 -> 密码加密 -> 创建用户
    登录 -> 查找用户 -> 验证密码 -> 检查状态 -> 生成令牌
    刷新 -> 解码令牌 -> 验证类型 -> 检查黑名单 -> 生成新令牌
    登出 -> 将令牌加入黑名单
"""

from datetime import timedelta
import time

import jwt
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.utils.error_codes import ErrorCode
from app.utils.exceptions import (
    AuthenticationException,
    ConflictException,
    ValidationException,
)
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)

__all__ = ["AuthService"]


class AuthService:
    """
    认证服务类。

    处理用户注册、登录、令牌刷新和登出等认证操作。
    所有认证逻辑都集中在这个服务中，便于统一管理和审计。

    Attributes:
        session: 数据库会话
        redis: Redis 连接（用于令牌黑名单）
        user_repo: 用户仓库
        settings: 应用配置

    使用示例:
        service = AuthService(session, redis)
        user = await service.register(register_request)
        tokens = await service.login(login_request)
    """

    def __init__(self, session: AsyncSession, redis: Redis):
        """
        初始化认证服务。

        Args:
            session: 异步数据库会话
            redis: Redis 异步连接
        """
        self.session = session
        self.redis = redis
        self.user_repo = UserRepository(session)
        self.settings = get_settings()

    async def register(self, request: RegisterRequest) -> User:
        """
        注册新用户。

        验证用户名和邮箱的唯一性，对密码进行加密后创建用户账户。

        Args:
            request: 注册请求数据，包含用户名、邮箱和密码

        Returns:
            User: 创建成功的用户实例

        Raises:
            ConflictException: 用户名或邮箱已被使用

        业务规则:
            - 用户名全局唯一
            - 邮箱全局唯一
            - 密码使用 bcrypt 加密存储
            - 新用户默认为激活状态
        """
        # 检查用户名唯一性
        existing_user = await self.user_repo.get_by_username(request.username)
        if existing_user:
            raise ConflictException(
                message="用户名已存在",
                code=ErrorCode.USERNAME_TAKEN,
            )

        # 检查邮箱唯一性
        existing_email = await self.user_repo.get_by_email(request.email)
        if existing_email:
            raise ConflictException(
                message="邮箱已被使用",
                code=ErrorCode.EMAIL_TAKEN,
            )

        # 密码加密
        hashed_password = hash_password(request.password)

        # 创建用户
        user = await self.user_repo.create(
            username=request.username,
            email=request.email,
            hashed_password=hashed_password,
        )
        await self.session.commit()

        return user

    async def login(self, request: LoginRequest) -> TokenResponse:
        """
        用户登录认证。

        验证用户凭证并生成 JWT 令牌对（Access Token + Refresh Token）。

        Args:
            request: 登录请求，包含用户名和密码

        Returns:
            TokenResponse: 包含 access_token、refresh_token 和过期时间

        Raises:
            AuthenticationException: 凭证无效或账户未激活

        令牌说明:
            - access_token: 用于 API 访问授权，短期有效
            - refresh_token: 用于刷新 access_token，长期有效
            - token_type: 固定为 "bearer"
            - expires_in: access_token 有效期（秒）
        """
        # 根据用户名查找用户
        user = await self.user_repo.get_by_username(request.username)
        if not user:
            raise AuthenticationException(
                message="用户名或密码错误",
                code=ErrorCode.INVALID_CREDENTIALS,
            )

        # 验证密码
        if not verify_password(request.password, user.hashed_password):
            raise AuthenticationException(
                message="用户名或密码错误",
                code=ErrorCode.INVALID_CREDENTIALS,
            )

        # 检查账户是否激活
        if not user.is_active:
            raise AuthenticationException(
                message="账户已被禁用",
                code=ErrorCode.USER_INACTIVE,
            )

        # 生成访问令牌
        access_token = create_access_token(
            user_id=user.id,
            private_key=self.settings.jwt_private_key,
            algorithm=self.settings.jwt_algorithm,
            expires_delta=timedelta(minutes=self.settings.jwt_access_token_expire_minutes),
        )

        # 生成刷新令牌
        refresh_token = create_refresh_token(
            user_id=user.id,
            private_key=self.settings.jwt_private_key,
            algorithm=self.settings.jwt_algorithm,
            expires_delta=timedelta(days=self.settings.jwt_refresh_token_expire_days),
        )

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=self.settings.jwt_access_token_expire_minutes * 60,
        )

    async def refresh(self, refresh_token: str) -> TokenResponse:
        """
        刷新访问令牌。

        使用有效的 Refresh Token 换取新的令牌对。
        旧的 Refresh Token 会被加入黑名单（Rotate Refresh Token 策略）。

        Args:
            refresh_token: 有效的 JWT 刷新令牌

        Returns:
            TokenResponse: 新的令牌对

        Raises:
            AuthenticationException: 令牌无效、已过期或已被撤销

        安全机制:
            - 验证令牌类型必须为 "refresh"
            - 检查令牌是否在黑名单中
            - 成功刷新后将旧令牌加入黑名单
        """
        try:
            # 解码并验证刷新令牌
            payload = decode_token(
                refresh_token,
                self.settings.jwt_public_key,
                self.settings.jwt_algorithm,
            )

            # 验证令牌类型
            if payload.get("type") != "refresh":
                raise AuthenticationException(
                    message="无效的令牌类型",
                    code=ErrorCode.REFRESH_TOKEN_INVALID,
                )

            user_id = int(payload["sub"])

            # 检查令牌是否在黑名单中
            is_blacklisted = await self.redis.get(f"blacklist:refresh:{refresh_token}")
            if is_blacklisted:
                raise AuthenticationException(
                    message="刷新令牌已被撤销",
                    code=ErrorCode.REFRESH_TOKEN_INVALID,
                )

            # 生成新的访问令牌
            new_access_token = create_access_token(
                user_id=user_id,
                private_key=self.settings.jwt_private_key,
                algorithm=self.settings.jwt_algorithm,
                expires_delta=timedelta(minutes=self.settings.jwt_access_token_expire_minutes),
            )

            # 生成新的刷新令牌
            new_refresh_token = create_refresh_token(
                user_id=user_id,
                private_key=self.settings.jwt_private_key,
                algorithm=self.settings.jwt_algorithm,
                expires_delta=timedelta(days=self.settings.jwt_refresh_token_expire_days),
            )

            # 将旧的刷新令牌加入黑名单（Rotate Refresh Token）
            await self.redis.setex(
                f"blacklist:refresh:{refresh_token}",
                self.settings.jwt_refresh_token_expire_days * 86400,  # 秒
                "1",
            )

            return TokenResponse(
                access_token=new_access_token,
                refresh_token=new_refresh_token,
                token_type="bearer",
                expires_in=self.settings.jwt_access_token_expire_minutes * 60,
            )

        except jwt.ExpiredSignatureError:
            raise AuthenticationException(
                message="刷新令牌已过期",
                code=ErrorCode.TOKEN_EXPIRED,
            )
        except jwt.InvalidTokenError:
            raise AuthenticationException(
                message="无效的刷新令牌",
                code=ErrorCode.REFRESH_TOKEN_INVALID,
            )

    async def logout(self, access_token: str) -> None:
        """
        用户登出。

        将访问令牌加入黑名单，使其立即失效。
        黑名单的 TTL 设置为令牌的剩余有效期。

        Args:
            access_token: 当前的 JWT 访问令牌

        注意:
            - 即使令牌已过期或无效，登出操作也不会报错
            - 客户端应同时清除本地存储的令牌
        """
        try:
            # 解码令牌获取过期时间
            payload = decode_token(
                access_token,
                self.settings.jwt_public_key,
                self.settings.jwt_algorithm,
            )

            # 计算剩余有效期
            exp = payload.get("exp")
            remaining_ttl = max(0, exp - int(time.time()))

            # 将令牌加入黑名单
            await self.redis.setex(
                f"blacklist:access:{access_token}",
                remaining_ttl,
                "1",
            )
        except jwt.InvalidTokenError:
            # 令牌已无效，无需处理
            pass
