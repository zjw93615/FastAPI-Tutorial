"""
Redis 异步客户端依赖模块。

本模块提供 Redis 连接池管理和 FastAPI 依赖注入功能。

主要功能:
    - 初始化和管理 Redis 连接池
    - 提供异步 Redis 客户端依赖注入
    - 自动处理连接池的生命周期

Redis 用途:
    - JWT 令牌黑名单（登出、令牌撤销）
    - 刷新令牌轮换的黑名单
    - 可扩展用于缓存、会话存储等

连接池配置:
    - 自动保持连接（socket_keepalive）
    - 健康检查（health_check_interval）
    - 连接超时控制（socket_connect_timeout）
"""

from typing import AsyncGenerator, Optional

from redis.asyncio import Redis

from app.config import get_settings

__all__ = ["get_redis", "init_redis_pool", "close_redis_pool"]


# 全局 Redis 客户端实例（单例模式）
_redis_client: Optional[Redis] = None


async def init_redis_pool() -> Redis:
    """
    初始化 Redis 连接池。

    采用单例模式，确保整个应用只创建一个 Redis 客户端实例。

    返回:
        Redis: 异步 Redis 客户端实例

    配置项（来自 settings）:
        - redis_host: Redis 服务器地址
        - redis_port: Redis 端口
        - redis_password: 认证密码（可选）
        - redis_db: 数据库索引
    """
    global _redis_client

    if _redis_client is None:
        settings = get_settings()
        _redis_client = Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            password=settings.redis_password if settings.redis_password else None,
            db=settings.redis_db,
            decode_responses=settings.redis_decode_responses,
            encoding="utf-8",
            socket_connect_timeout=5,
            socket_keepalive=True,
            health_check_interval=30,
        )

    return _redis_client


async def close_redis_pool() -> None:
    """
    关闭 Redis 连接池。

    释放所有 Redis 连接资源。应在应用关闭时调用。

    调用时机:
        - 应用关闭时（在 lifespan 中调用）
        - 测试清理阶段
    """
    global _redis_client

    if _redis_client is not None:
        await _redis_client.aclose()
        _redis_client = None


async def get_redis() -> AsyncGenerator[Redis, None]:
    """
    获取 Redis 客户端的 FastAPI 依赖项。

    作为生成器函数，提供 Redis 客户端供请求处理使用。
    连接由连接池管理，无需在每次请求后关闭。

    返回:
        AsyncGenerator[Redis, None]: Redis 客户端生成器

    使用示例:
        @router.get("/cache/{key}")
        async def get_cache(
            key: str,
            redis: Redis = Depends(get_redis)
        ):
            value = await redis.get(key)
            return {"value": value}

    注意:
        - Redis 客户端由连接池管理，无需手动关闭
        - 连接会自动复用，性能优于每次新建连接
    """
    # 确保连接池已初始化
    redis_client = await init_redis_pool()
    try:
        yield redis_client
    finally:
        # 连接由连接池管理，无需在此关闭
        pass
