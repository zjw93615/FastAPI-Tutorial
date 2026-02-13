"""数据库依赖模块。

本模块提供用于 FastAPI 路由注入的异步数据库会话依赖。

主要功能:
    - 提供异步数据库会话的依赖注入
    - 自动管理会话生命周期（请求结束后自动关闭）
    - 支持事务的自动提交和回滚

使用方式:
    @router.get("/users")
    async def get_users(db: AsyncSession = Depends(get_db)):
        result = await db.execute(select(User))
        return result.scalars().all()

设计说明:
    - 每个请求获得独立的数据库会话
    - 会话在请求处理完成后自动关闭
    - 事务管理由服务层控制（显式调用 commit）
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session

__all__ = ["get_db"]


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话的 FastAPI 依赖项。

    作为生成器函数，在请求处理期间提供数据库会话，
    并在请求结束后自动清理会话资源。

    返回:
        AsyncGenerator[AsyncSession, None]: 异步数据库会话生成器

    使用示例:
        @router.get("/users/{user_id}")
        async def get_user(
            user_id: int,
            db: AsyncSession = Depends(get_db)
        ):
            # db 是一个可用的异步会话
            result = await db.execute(
                select(User).where(User.id == user_id)
            )
            return result.scalar_one_or_none()

    生命周期:
        1. 请求到达时，从连接池获取会话
        2. 会话在整个请求期间保持活跃
        3. 请求结束时（无论成功或失败），自动关闭会话
        4. 连接返回到连接池供后续请求使用
    """
    # 委托给 session 模块的会话生成器
    async for session in get_db_session():
        yield session