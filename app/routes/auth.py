"""
认证路由模块。

本模块提供用户认证相关的 API 端点，包括：
    - 用户注册（/register）
    - 用户登录（/login）
    - 令牌刷新（/refresh）
    - 用户登出（/logout）

所有端点均为公开访问，无需认证（登出除外）。

安全机制:
    - 密码使用 bcrypt 算法加密存储
    - JWT 令牌采用 RS256 非对称加密
    - Refresh Token 支持轮换机制，旧令牌自动失效
    - 登出时 Access Token 加入 Redis 黑名单
"""

from fastapi import APIRouter, Depends, Header
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db
from app.dependencies.redis import get_redis
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserResponse
from app.services.auth import AuthService
from app.utils.response import success_response

# 创建认证路由器，所有端点以 /auth 为前缀
router = APIRouter(prefix="/auth", tags=["认证管理"])


@router.post("/register", summary="用户注册")
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    """
    注册新用户账号。

    请求参数:
        - username: 用户名（唯一）
        - email: 邮箱地址（唯一）
        - password: 密码（明文，后端加密存储）

    返回:
        - 新创建的用户信息（不含密码）

    异常:
        - 400: 用户名或邮箱已存在
    """
    auth_service = AuthService(db, redis)
    user = await auth_service.register(request)
    return success_response(
        data=UserResponse.model_validate(user).model_dump(),
        message="用户注册成功",
    )


@router.post("/login", summary="用户登录")
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    """
    用户登录认证。

    请求参数:
        - username: 用户名
        - password: 密码

    返回:
        - access_token: 访问令牌（用于 API 认证，有效期较短）
        - refresh_token: 刷新令牌（用于换取新令牌，有效期较长）
        - token_type: 令牌类型（固定为 "bearer"）

    异常:
        - 401: 用户名或密码错误
        - 403: 用户账号已禁用
    """
    auth_service = AuthService(db, redis)
    tokens = await auth_service.login(request)
    return success_response(
        data=tokens.model_dump(),
        message="登录成功",
    )


@router.post("/refresh", summary="刷新访问令牌")
async def refresh_token(
    request: RefreshRequest,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    """
    使用 Refresh Token 换取新的令牌对。

    请求参数:
        - refresh_token: 有效的刷新令牌

    返回:
        - access_token: 新的访问令牌
        - refresh_token: 新的刷新令牌（旧令牌自动失效）
        - token_type: 令牌类型

    安全机制:
        - 实现令牌轮换（Token Rotation）
        - 旧的 Refresh Token 在使用后立即加入黑名单
        - 防止令牌被窃取后的重放攻击

    异常:
        - 401: 刷新令牌无效或已过期
    """
    auth_service = AuthService(db, redis)
    tokens = await auth_service.refresh(request.refresh_token)
    return success_response(
        data=tokens.model_dump(),
        message="令牌刷新成功",
    )


@router.post("/logout", summary="用户登出")
async def logout(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    """
    用户登出，使当前令牌失效。

    请求头:
        - Authorization: Bearer <access_token>

    处理流程:
        1. 从请求头提取 Access Token
        2. 将令牌加入 Redis 黑名单
        3. 黑名单过期时间与令牌剩余有效期一致

    注意:
        - 登出后该 Access Token 将无法再使用
        - 如需完全登出，客户端应同时丢弃 Refresh Token
    """
    # 从 Authorization 请求头提取 Bearer Token
    access_token = authorization.replace("Bearer ", "", 1)
    auth_service = AuthService(db, redis)
    await auth_service.logout(access_token)
    return success_response(message="登出成功")