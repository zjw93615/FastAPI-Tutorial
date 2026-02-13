"""
依赖注入（Dependencies）模块。

本包包含所有 FastAPI 依赖注入项的定义。

模块组成:
    - auth: 认证依赖（JWT 令牌验证、获取当前用户）
    - permission: 权限依赖（RBAC 权限检查）
    - database: 数据库依赖（异步会话注入）
    - redis: Redis 依赖（缓存客户端注入）

FastAPI 依赖注入说明:
    FastAPI 的依赖注入系统用于:
    1. 共享代码逻辑（如认证检查）
    2. 数据库/缓存连接管理
    3. 请求参数验证和转换
    4. 权限验证和授权

使用示例:
    from fastapi import Depends
    from app.dependencies.auth import get_current_user
    from app.dependencies.database import get_db

    @router.get("/profile")
    async def get_profile(
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
    ):
        # current_user 和 db 由依赖注入系统自动提供
        ...
"""

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.dependencies.permission import require_permissions
from app.dependencies.redis import get_redis, init_redis_pool, close_redis_pool

__all__ = [
    "get_current_user",
    "get_db",
    "require_permissions",
    "get_redis",
    "init_redis_pool",
    "close_redis_pool",
]
