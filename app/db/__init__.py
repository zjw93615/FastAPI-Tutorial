"""
数据库模块。

本模块提供数据库连接和会话管理功能。

子模块:
    - session: 异步数据库会话管理

导出:
    - get_async_engine: 获取异步数据库引擎
    - dispose_engine: 释放引擎资源
    - async_session_maker: 异步会话工厂
    - get_db_session: 依赖注入函数
"""

from app.db.session import (
    async_session_maker,
    dispose_engine,
    get_async_engine,
    get_db_session,
)

__all__ = [
    "get_async_engine",
    "dispose_engine",
    "async_session_maker",
    "get_db_session",
]
