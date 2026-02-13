"""
Alembic 数据库迁移配置文件。

本文件是 Alembic 迁移工具的核心配置，用于管理数据库 Schema 版本。

功能说明:
    - 配置数据库连接
    - 注册所有 ORM 模型
    - 支持离线和在线迁移模式
    - 支持异步数据库驱动（asyncpg）

常用命令:
    # 创建新的迁移文件
    alembic revision --autogenerate -m "描述信息"

    # 升级到最新版本
    alembic upgrade head

    # 回滚一个版本
    alembic downgrade -1

    # 查看当前版本
    alembic current

    # 查看迁移历史
    alembic history

注意事项:
    1. 新增模型后需要在此文件中导入
    2. autogenerate 可能无法检测到所有变更（如列名修改）
    3. 生产环境迁移前请先备份数据库
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.config.settings import settings
from app.models.base import Base

# -----------------------------------------------------------------------------
# 导入所有模型，确保它们注册到 Base.metadata
# 新增模型时必须在此处添加导入
# -----------------------------------------------------------------------------
from app.models.article import Article  # noqa: F401
from app.models.permission import Permission  # noqa: F401
from app.models.role import Role  # noqa: F401
from app.models.user import User  # noqa: F401

# Alembic 配置对象
config = context.config

# 使用应用配置覆盖数据库 URL
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# 配置 Python 日志
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 设置模型元数据，用于 autogenerate 功能
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    在离线模式下运行迁移。

    离线模式不需要实际的数据库连接，而是生成 SQL 脚本。
    适用于需要手动审核或在无法直连数据库的环境中使用。

    生成的 SQL 可以通过以下命令查看:
        alembic upgrade head --sql
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,  # 将参数直接嵌入 SQL
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """
    使用数据库连接执行迁移。

    这是实际执行迁移的核心函数，被在线模式调用。

    参数:
        connection: SQLAlchemy 数据库连接对象
    """
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """
    在异步模式下运行迁移。

    由于使用 asyncpg 异步数据库驱动，需要通过异步方式执行迁移。
    使用 NullPool 避免连接池问题。
    """
    configuration = config.get_section(config.config_ini_section, {})
    configuration["sqlalchemy.url"] = settings.DATABASE_URL

    # 创建异步引擎，使用 NullPool 禁用连接池
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        # run_sync 允许在异步上下文中运行同步代码
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """
    在在线模式下运行迁移。

    在线模式直接连接数据库执行迁移，是最常用的迁移方式。
    通过 asyncio.run() 启动异步迁移函数。
    """
    import asyncio

    asyncio.run(run_async_migrations())


# -----------------------------------------------------------------------------
# 根据运行模式选择迁移函数
# -----------------------------------------------------------------------------
if context.is_offline_mode():
    # 离线模式：生成 SQL 脚本
    run_migrations_offline()
else:
    # 在线模式：直接执行迁移
    run_migrations_online()
