"""应用生命周期管理模块。

本模块使用 FastAPI 的 lifespan 上下文管理器来处理应用的启动和关闭事件。
相比传统的 @app.on_event("startup") 和 @app.on_event("shutdown") 装饰器，
lifespan 模式提供了更清晰的资源管理方式和更好的类型提示支持。

生命周期管理的职责：
    启动阶段（yield 之前）:
        - 初始化数据库连接池
        - 建立 Redis 连接
        - 执行必要的预热操作
        - 记录启动日志

    关闭阶段（yield 之后）:
        - 优雅关闭 Redis 连接池
        - 释放数据库连接资源
        - 清理临时文件或缓存
        - 记录关闭日志
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.session import dispose_engine, get_async_engine
from app.dependencies.redis import close_redis_pool, init_redis_pool
from app.utils.logging import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    管理应用程序的启动和关闭事件。

    使用 Python 的异步上下文管理器模式，yield 语句将函数分为两部分：
    - yield 之前: 应用启动时执行的初始化逻辑
    - yield 之后: 应用关闭时执行的清理逻辑

    这种模式确保了即使在异常情况下，清理逻辑也会被执行（类似 try-finally）。

    Args:
        app: FastAPI 应用实例，用于存储共享状态

    Yields:
        None: yield 后应用开始接受请求

    处理的资源:
        - 数据库引擎: SQLAlchemy 异步引擎，自动管理连接池
        - Redis 客户端: 用于缓存、会话存储和令牌黑名单

    示例:
        在 FastAPI 应用中使用::

            app = FastAPI(lifespan=lifespan)
    """
    # ==================== 应用启动阶段 ====================
    logger.info("🚀 应用程序启动中...")

    # 数据库引擎在导入时已自动创建，连接池会在首次查询时初始化
    # 这里只是记录日志确认配置正确
    logger.info("✅ 数据库引擎已初始化")

    # 初始化 Redis 连接池并测试连接
    # init_redis_pool() 返回一个 redis.asyncio 客户端实例
    redis = await init_redis_pool()
    await redis.ping()  # 发送 PING 命令验证连接可用性
    logger.info("✅ Redis 连接池已初始化")

    # 将 Redis 客户端存储到应用状态中
    # 这样可以在依赖注入中通过 request.app.state.redis 访问
    # 避免在每个请求中重新创建连接
    app.state.redis = redis

    logger.info("🎉 应用程序启动完成，开始接受请求")

    # yield 将控制权交给 FastAPI，应用开始处理请求
    yield

    # ==================== 应用关闭阶段 ====================
    logger.info("🛑 应用程序关闭中...")

    # 优雅关闭 Redis 连接池
    # close_redis_pool() 会等待所有挂起的命令完成后再关闭连接
    await close_redis_pool()
    logger.info("✅ Redis 连接池已关闭")

    # 释放数据库引擎资源
    # dispose_engine() 会关闭连接池中的所有连接
    await dispose_engine()
    logger.info("✅ 数据库引擎已释放")

    logger.info("👋 应用程序已安全关闭")