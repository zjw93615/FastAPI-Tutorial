"""
全局测试 Fixtures。

本模块提供所有测试共享的 fixtures，包括：
- 数据库会话 Mock
- Redis 连接 Mock
- 示例用户、文章等测试数据
- JWT 密钥对

使用方式:
    在测试文件中直接使用 fixture 名称作为参数即可自动注入。
"""

from datetime import datetime, timezone
from typing import Any, AsyncGenerator, Generator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.models.user import User
from app.models.article import Article
from app.models.role import Role
from app.models.permission import Permission


# ==================== JWT 密钥对 Fixtures ====================

@pytest.fixture(scope="session")
def rsa_key_pair() -> dict[str, str]:
    """
    生成测试用 RSA 密钥对。
    
    使用 session scope 避免每个测试都生成新密钥。
    
    Returns:
        dict: 包含 private_key 和 public_key 的字典
    """
    # 生成 RSA 密钥对
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    
    # 导出私钥（PEM 格式）
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")
    
    # 导出公钥（PEM 格式）
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    
    return {
        "private_key": private_pem,
        "public_key": public_pem,
    }


# ==================== Mock Fixtures ====================

@pytest.fixture
def mock_session() -> AsyncMock:
    """
    创建模拟的异步数据库会话。
    
    提供 commit、rollback、refresh、execute 等方法的 AsyncMock。
    
    Returns:
        AsyncMock: 模拟的 AsyncSession
    """
    session = AsyncMock()
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock()
    session.flush = AsyncMock()
    session.close = AsyncMock()
    return session


@pytest.fixture
def mock_redis() -> AsyncMock:
    """
    创建模拟的 Redis 异步客户端。
    
    提供 get、set、setex、delete 等方法的 AsyncMock。
    
    Returns:
        AsyncMock: 模拟的 Redis 客户端
    """
    redis = AsyncMock()
    redis.get = AsyncMock(return_value=None)
    redis.set = AsyncMock(return_value=True)
    redis.setex = AsyncMock(return_value=True)
    redis.delete = AsyncMock(return_value=1)
    redis.exists = AsyncMock(return_value=False)
    redis.expire = AsyncMock(return_value=True)
    return redis


# ==================== 示例数据 Fixtures ====================

@pytest.fixture
def sample_user() -> MagicMock:
    """
    创建示例用户对象。
    
    使用 MagicMock 模拟，避免 SQLAlchemy 模型关系问题。
    
    Returns:
        MagicMock: 模拟的用户实例
    """
    user = MagicMock(spec=User)
    user.id = 1
    user.username = "testuser"
    user.email = "test@example.com"
    user.hashed_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.NTQu0zLYqkKXXS"  # "password123"
    user.is_active = True
    user.is_deleted = False
    user.roles = []
    user.created_at = datetime.now(timezone.utc)
    user.updated_at = datetime.now(timezone.utc)
    return user


@pytest.fixture
def sample_inactive_user() -> MagicMock:
    """
    创建已禁用的示例用户。
    
    使用 MagicMock 模拟，避免 SQLAlchemy 模型关系问题。
    
    Returns:
        MagicMock: 模拟的用户实例 (is_active=False)
    """
    user = MagicMock(spec=User)
    user.id = 2
    user.username = "inactiveuser"
    user.email = "inactive@example.com"
    user.hashed_password = "$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.NTQu0zLYqkKXXS"
    user.is_active = False
    user.is_deleted = False
    user.roles = []
    user.created_at = datetime.now(timezone.utc)
    user.updated_at = datetime.now(timezone.utc)
    return user


@pytest.fixture
def sample_article(sample_user: User) -> MagicMock:
    """
    创建示例文章对象。
    
    使用 MagicMock 模拟，避免 SQLAlchemy 模型实例化问题。
    
    Args:
        sample_user: 作为文章作者的用户
    
    Returns:
        MagicMock: 模拟的文章实例
    """
    article = MagicMock(spec=Article)
    article.id = 1
    article.title = "测试文章"
    article.content = "这是一篇测试文章的内容。"
    article.summary = "测试摘要"
    article.author_id = sample_user.id
    article.status = "published"
    article.is_deleted = False
    article.created_at = datetime.now(timezone.utc)
    article.updated_at = datetime.now(timezone.utc)
    article.author = sample_user
    return article


@pytest.fixture
def sample_role() -> MagicMock:
    """
    创建示例角色对象。
    
    使用 MagicMock 模拟，避免 SQLAlchemy 模型实例化问题。
    
    Returns:
        MagicMock: 模拟的角色实例
    """
    role = MagicMock(spec=Role)
    role.id = 1
    role.name = "admin"
    role.display_name = "管理员"
    role.description = "管理员角色"
    role.is_builtin = False
    role.is_deleted = False
    role.permissions = []
    role.created_at = datetime.now(timezone.utc)
    role.updated_at = datetime.now(timezone.utc)
    return role


@pytest.fixture
def sample_permission() -> MagicMock:
    """
    创建示例权限对象。
    
    使用 MagicMock 模拟，避免 SQLAlchemy 模型实例化问题。
    
    Returns:
        MagicMock: 模拟的权限实例
    """
    permission = MagicMock(spec=Permission)
    permission.id = 1
    permission.code = "article:create"
    permission.display_name = "创建文章"
    permission.description = "允许创建文章"
    permission.is_deleted = False
    permission.created_at = datetime.now(timezone.utc)
    permission.updated_at = datetime.now(timezone.utc)
    return permission


# ==================== 设置 Mock Fixtures ====================

@pytest.fixture
def mock_settings(rsa_key_pair: dict[str, str]) -> MagicMock:
    """
    创建模拟的应用设置对象。
    
    Args:
        rsa_key_pair: RSA 密钥对
    
    Returns:
        MagicMock: 模拟的 Settings 对象
    """
    settings = MagicMock()
    settings.jwt_private_key = rsa_key_pair["private_key"]
    settings.jwt_public_key = rsa_key_pair["public_key"]
    settings.jwt_algorithm = "RS256"
    settings.jwt_access_token_expire_minutes = 30
    settings.jwt_refresh_token_expire_days = 7
    return settings
