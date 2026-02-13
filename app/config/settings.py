"""
应用配置模块 - 基于 Pydantic Settings 的配置管理。

本模块使用 Pydantic Settings V2 来管理应用程序配置，提供：
1. 环境变量自动加载（支持 .env 文件）
2. 类型验证和转换
3. 默认值设定
4. 配置项分组管理

配置加载优先级（从高到低）：
    1. 系统环境变量
    2. .env 文件中的变量
    3. 代码中定义的默认值

使用方法：
    from app.config.settings import settings
    print(settings.APP_NAME)  # 通过属性访问配置

注意事项：
    - 所有配置在初始化后不可修改（frozen=True）
    - 敏感信息（密码、密钥）应通过环境变量配置，不要硬编码
    - JWT 密钥文件路径应确保文件存在且权限正确
"""

import json
from pathlib import Path
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    应用程序配置类。

    使用 Pydantic Settings 实现配置管理，支持环境变量和 .env 文件。
    所有配置项在初始化后不可修改（frozen=True），确保运行时配置的一致性。

    配置分组：
        - 应用基础配置：应用名称、版本、环境、调试模式
        - 数据库配置：MySQL 连接参数和连接池设置
        - Redis 配置：缓存和会话存储连接参数
        - JWT 配置：令牌签名算法和有效期
        - CORS 配置：跨域资源共享设置
        - 日志配置：日志级别、格式和轮转策略
        - 安全配置：密码哈希强度和慢请求阈值
        - 分页配置：默认分页参数
    """

    # Pydantic Settings 模型配置
    model_config = SettingsConfigDict(
        env_file=".env",  # 环境变量文件路径
        env_file_encoding="utf-8",  # 文件编码
        case_sensitive=False,  # 环境变量名不区分大小写
        frozen=True,  # 配置对象不可变
        extra="ignore",  # 忽略未知的环境变量
    )

    # ================================================================
    # 应用基础配置
    # 这些配置控制应用的基本信息和运行模式
    # ================================================================
    app_name: str = Field(default="FastAPI Enterprise Scaffold", alias="APP_NAME")  # 应用名称
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")  # 应用版本号
    app_env: str = Field(default="development", alias="APP_ENV")  # 运行环境
    app_debug: bool = Field(default=True, alias="APP_DEBUG")  # 调试模式开关
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")  # 监听地址
    app_port: int = Field(default=8000, alias="APP_PORT")  # 监听端口

    # ================================================================
    # 数据库配置（支持 PostgreSQL 和 MySQL）
    # 使用 SQLAlchemy 2.0 异步引擎
    # PostgreSQL 推荐使用 asyncpg 驱动，MySQL 推荐使用 aiomysql 驱动
    # ================================================================
    database_type: str = Field(default="postgresql", alias="DATABASE_TYPE")  # 数据库类型: postgresql 或 mysql
    database_driver: str = Field(default="asyncpg", alias="DATABASE_DRIVER")  # 异步数据库驱动
    database_host: str = Field(default="localhost", alias="DATABASE_HOST")  # 数据库服务器地址
    database_port: int = Field(default=5432, alias="DATABASE_PORT")  # 数据库端口
    database_user: str = Field(default="fastapi", alias="DATABASE_USER")  # 数据库用户名
    database_password: str = Field(default="fastapi123", alias="DATABASE_PASSWORD")  # 数据库密码（敏感）
    database_name: str = Field(default="fastapi_db", alias="DATABASE_NAME")  # 数据库名称
    database_echo: bool = Field(default=False, alias="DATABASE_ECHO")  # 是否输出SQL语句
    database_pool_size: int = Field(default=10, alias="DATABASE_POOL_SIZE")  # 连接池大小
    database_max_overflow: int = Field(default=20, alias="DATABASE_MAX_OVERFLOW")  # 最大溢出连接数

    @property
    def database_url(self) -> str:
        """
        构建异步数据库连接 URL。

        支持的格式:
            - PostgreSQL: postgresql+asyncpg://<user>:<password>@<host>:<port>/<database>
            - MySQL: mysql+aiomysql://<user>:<password>@<host>:<port>/<database>

        Returns:
            str: SQLAlchemy 异步数据库连接字符串
        """
        return (
            f"{self.database_type}+{self.database_driver}://{self.database_user}:"
            f"{self.database_password}@{self.database_host}:"
            f"{self.database_port}/{self.database_name}"
        )

    @property
    def DATABASE_URL(self) -> str:
        """
        数据库连接 URL（大写别名）。
        
        提供与 alembic/env.py 等外部工具的兼容性。
        
        Returns:
            str: SQLAlchemy 异步数据库连接字符串
        """
        return self.database_url

    @property
    def sync_database_url(self) -> str:
        """
        构建同步数据库连接 URL（用于 Alembic 迁移）。

        Alembic 需要同步驱动来执行迁移：
            - PostgreSQL: postgresql+psycopg2://<user>:<password>@<host>:<port>/<database>
            - MySQL: mysql+pymysql://<user>:<password>@<host>:<port>/<database>

        Returns:
            str: SQLAlchemy 同步数据库连接字符串
        """
        if self.database_type == "postgresql":
            sync_driver = "psycopg2"
        else:
            sync_driver = "pymysql"
        return (
            f"{self.database_type}+{sync_driver}://{self.database_user}:"
            f"{self.database_password}@{self.database_host}:"
            f"{self.database_port}/{self.database_name}"
        )

    # ================================================================
    # Redis 配置
    # 用于令牌黑名单、会话缓存、分布式锁等场景
    # ================================================================
    redis_host: str = Field(default="localhost", alias="REDIS_HOST")  # Redis 服务器地址
    redis_port: int = Field(default=6379, alias="REDIS_PORT")  # Redis 端口
    redis_password: str = Field(default="", alias="REDIS_PASSWORD")  # Redis 密码
    redis_db: int = Field(default=0, alias="REDIS_DB")  # Redis 数据库编号
    redis_decode_responses: bool = Field(default=True, alias="REDIS_DECODE_RESPONSES")  # 自动解码响应

    # ================================================================
    # JWT 配置（RS256 非对称加密）
    # RS256 使用 RSA 私钥签名、公钥验证，比 HS256 更安全
    # ================================================================
    jwt_algorithm: str = Field(default="RS256", alias="JWT_ALGORITHM")  # JWT 签名算法
    jwt_private_key_path: str = Field(
        default="keys/private_key.pem", alias="JWT_PRIVATE_KEY_PATH"
    )  # RSA 私钥文件路径
    jwt_public_key_path: str = Field(
        default="keys/public_key.pem", alias="JWT_PUBLIC_KEY_PATH"
    )  # RSA 公钥文件路径
    jwt_access_token_expire_minutes: int = Field(
        default=30, alias="JWT_ACCESS_TOKEN_EXPIRE_MINUTES"
    )  # 访问令牌有效期（分钟）
    jwt_refresh_token_expire_days: int = Field(
        default=7, alias="JWT_REFRESH_TOKEN_EXPIRE_DAYS"
    )  # 刷新令牌有效期（天）

    @property
    def jwt_private_key(self) -> str:
        """
        加载 RSA 私钥用于签名令牌。

        私钥用于创建 JWT 签名，应妥善保管，不可泄露。

        Returns:
            str: PEM 格式的 RSA 私钥内容

        Raises:
            FileNotFoundError: 私钥文件不存在时抛出
        """
        key_path = Path(self.jwt_private_key_path)
        if not key_path.exists():
            raise FileNotFoundError(
                f"JWT 私钥文件未找到: {key_path.absolute()}"
            )
        return key_path.read_text(encoding="utf-8")

    @property
    def jwt_public_key(self) -> str:
        """
        加载 RSA 公钥用于验证令牌。

        公钥可以公开分发，用于验证 JWT 签名的有效性。

        Returns:
            str: PEM 格式的 RSA 公钥内容

        Raises:
            FileNotFoundError: 公钥文件不存在时抛出
        """
        key_path = Path(self.jwt_public_key_path)
        if not key_path.exists():
            raise FileNotFoundError(
                f"JWT 公钥文件未找到: {key_path.absolute()}"
            )
        return key_path.read_text(encoding="utf-8")

    # ================================================================
    # CORS 跨域资源共享配置
    # 允许前端应用从不同域名访问 API
    # ================================================================
    cors_origins: list[str] = Field(
        default=["http://localhost:3000"], alias="CORS_ORIGINS"
    )  # 允许的跨域来源列表
    cors_allow_credentials: bool = Field(default=True, alias="CORS_ALLOW_CREDENTIALS")  # 允许携带凭证
    cors_allow_methods: list[str] = Field(default=["*"], alias="CORS_ALLOW_METHODS")  # 允许的HTTP方法
    cors_allow_headers: list[str] = Field(default=["*"], alias="CORS_ALLOW_HEADERS")  # 允许的请求头

    @field_validator("cors_origins", "cors_allow_methods", "cors_allow_headers", mode="before")
    @classmethod
    def parse_json_list(cls, v: Any) -> list[str]:
        """
        解析 CORS 配置中的列表值。

        环境变量只能是字符串，此验证器将 JSON 数组字符串解析为 Python 列表。
        例如: '["http://localhost:3000", "http://localhost:8080"]' -> ["...", "..."]

        Args:
            v: 输入值，可能是字符串或列表

        Returns:
            list[str]: 解析后的字符串列表
        """
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                return parsed if isinstance(parsed, list) else [v]
            except json.JSONDecodeError:
                # 如果不是有效的 JSON，将其作为单个值
                return [v]
        return v if isinstance(v, list) else [v]

    # ================================================================
    # 日志配置
    # 使用 Loguru 进行结构化日志记录
    # ================================================================
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")  # 日志级别
    log_format: str = Field(default="json", alias="LOG_FORMAT")  # 日志格式：json 或 text
    log_rotation: str = Field(default="500 MB", alias="LOG_ROTATION")  # 日志轮转条件
    log_retention: str = Field(default="7 days", alias="LOG_RETENTION")  # 日志保留时间
    log_console_enabled: bool = Field(default=True, alias="LOG_CONSOLE_ENABLED")  # 启用控制台日志
    log_file_enabled: bool = Field(default=True, alias="LOG_FILE_ENABLED")  # 启用文件日志

    # ================================================================
    # 安全配置
    # 控制密码哈希强度和性能监控
    # ================================================================
    bcrypt_rounds: int = Field(default=12, alias="BCRYPT_ROUNDS", ge=4, le=31)  # Bcrypt 哈希轮数
    slow_request_threshold: float = Field(
        default=3.0, alias="SLOW_REQUEST_THRESHOLD", gt=0
    )  # 慢请求阈值（秒）

    # ================================================================
    # 分页配置
    # 控制列表查询的默认分页行为
    # ================================================================
    default_page_size: int = Field(default=20, alias="DEFAULT_PAGE_SIZE", ge=1)  # 默认每页记录数
    max_page_size: int = Field(default=100, alias="MAX_PAGE_SIZE", ge=1)  # 每页最大记录数限制

    # ================================================================
    # 便捷属性别名（提供大写格式的访问方式）
    # ================================================================
    @property
    def APP_NAME(self) -> str:
        """应用名称（大写别名）"""
        return self.app_name

    @property
    def APP_VERSION(self) -> str:
        """应用版本（大写别名）"""
        return self.app_version

    @property
    def DEBUG(self) -> bool:
        """调试模式（大写别名）"""
        return self.app_debug

    @property
    def CORS_ORIGINS(self) -> list[str]:
        """CORS 允许源列表（大写别名）"""
        return self.cors_origins


# 创建全局配置单例
# 应用启动时自动从环境变量和 .env 文件加载配置
settings = Settings()
