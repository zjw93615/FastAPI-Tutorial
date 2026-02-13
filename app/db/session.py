"""
异步 SQLAlchemy 数据库会话管理模块。

本模块提供异步数据库连接和会话管理功能。

核心组件:
    - get_async_engine: 获取/创建异步数据库引擎（单例模式）
    - dispose_engine: 释放引擎资源（应用关闭时调用）
    - async_session_maker: 异步会话工厂
    - get_db_session: FastAPI 依赖注入函数

连接池配置:
    - pool_size: 连接池大小（默认 5）
    - max_overflow: 最大溢出连接数（默认 10）
    - pool_pre_ping: 使用前验证连接有效性
    - pool_recycle: 连接回收时间（1 小时）

使用方式:
    @app.get("/example")
    async def example(db: AsyncSession = Depends(get_db_session)):
        result = await db.execute(select(User))
        return result.scalars().all()
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import get_settings

__all__ = ["async_session_maker", "get_async_engine", "dispose_engine"]


# -----------------------------------------------------------------------------
# 全局异步引擎实例（单例模式）
# -----------------------------------------------------------------------------
_async_engine: AsyncEngine | None = None


def get_async_engine() -> AsyncEngine:
    """
    获取或创建异步 SQLAlchemy 引擎。

    使用单例模式确保整个应用只有一个数据库引擎实例。

    返回:
        AsyncEngine: 配置好的异步数据库引擎

    引擎配置:
        - echo: 是否打印 SQL 语句（调试用）
        - pool_size: 连接池基础大小
        - max_overflow: 超出基础大小的最大连接数
        - pool_pre_ping: 使用连接前先验证其有效性
        - pool_recycle: 连接最大存活时间（秒）
    """
    global _async_engine

    if _async_engine is None:
        settings = get_settings()
        _async_engine = create_async_engine(
            settings.database_url,
            echo=settings.database_echo,
            pool_size=settings.database_pool_size,
            max_overflow=settings.database_max_overflow,
            pool_pre_ping=True,  # 使用前验证连接有效性
            pool_recycle=3600,  # 1 小时后回收连接
        )

    return _async_engine


async def dispose_engine() -> None:
    """
    释放异步引擎资源，关闭所有数据库连接。

    应在应用关闭时调用（通过 lifespan 上下文管理器）。
    """
    global _async_engine

    if _async_engine is not None:
        await _async_engine.dispose()
        _async_engine = None


# -----------------------------------------------------------------------------
# 异步会话工厂
# -----------------------------------------------------------------------------
async_session_maker = async_sessionmaker(
    bind=get_async_engine(),
    class_=AsyncSession,
    expire_on_commit=False,  # 提交后不过期对象，避免延迟加载错误
    autoflush=False,  # 禁用自动刷新，手动控制
    autocommit=False,  # 禁用自动提交，手动管理事务
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI 依赖注入函数，提供异步数据库会话。

    这是一个异步生成器函数，用于 FastAPI 的依赖注入系统。
    会话在请求结束时自动处理：
        - 成功时自动提交事务
        - 异常时自动回滚事务
        - 最终始终关闭会话

    Yields:
        AsyncSession: 异步数据库会话

    使用示例:
        async def get_user(
            user_id: int,
            db: AsyncSession = Depends(get_db_session)
        ):
            return await db.get(User, user_id)
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()  # 请求成功，提交事务
        except Exception:
            await session.rollback()  # 发生异常，回滚事务
            raise
        finally:
            await session.close()  # 始终关闭会话
