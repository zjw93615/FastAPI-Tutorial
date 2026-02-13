"""
安全工具模块。

本模块提供密码哈希和 JWT 令牌管理功能。

主要功能:
    - 密码哈希与验证（bcrypt 算法）
    - JWT 访问令牌生成与验证
    - JWT 刷新令牌生成与验证

安全特性:
    - 使用 bcrypt 算法哈希密码（自动加盐）
    - 使用 RS256 非对称加密签名 JWT
    - 支持令牌类型区分（access/refresh）
    - 支持令牌过期时间控制

JWT 令牌结构:
    {
        "sub": "用户ID",
        "type": "access|refresh",
        "iat": "签发时间",
        "exp": "过期时间"
    }
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import jwt
from passlib.context import CryptContext

__all__ = [
    "hash_password",
    "verify_password",
    "create_access_token",
    "create_refresh_token",
    "decode_token",
]


# ==================== 密码哈希配置 ====================

# Bcrypt 密码上下文
# schemes: 使用 bcrypt 算法
# deprecated: 自动处理过时的哈希算法
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ==================== 密码处理函数 ====================

def hash_password(password: str) -> str:
    """
    使用 bcrypt 算法哈希明文密码。

    参数:
        password: 明文密码

    返回:
        str: 哈希后的密码字符串

    安全特性:
        - bcrypt 自动生成随机盐值
        - 每次哈希结果不同（即使相同密码）
        - 计算成本可配置（抗暴力破解）

    示例:
        >>> hashed = hash_password("my_password")
        >>> # 结果类似: "$2b$12$..."
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证明文密码与哈希密码是否匹配。

    参数:
        plain_password: 待验证的明文密码
        hashed_password: 存储的哈希密码

    返回:
        bool: 密码匹配返回 True，否则返回 False

    安全特性:
        - 使用恒定时间比较，防止时序攻击
        - 自动处理不同版本的 bcrypt 哈希
    """
    return pwd_context.verify(plain_password, hashed_password)


# ==================== JWT 令牌处理函数 ====================

def create_access_token(
    user_id: int,
    private_key: str,
    algorithm: str = "RS256",
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[dict[str, Any]] = None,
) -> str:
    """
    使用 RS256 非对称加密创建 JWT 访问令牌。

    参数:
        user_id: 嵌入令牌的用户 ID
        private_key: RSA 私钥（用于签名）
        algorithm: JWT 算法（默认 RS256）
        expires_delta: 令牌有效期（默认 30 分钟）
        additional_claims: 附加的 JWT 声明

    返回:
        str: 编码后的 JWT 令牌字符串

    令牌载荷:
        - sub: 用户 ID（字符串格式）
        - type: "access"（令牌类型）
        - iat: 签发时间（ISO 8601）
        - exp: 过期时间（ISO 8601）

    安全说明:
        - RS256 使用私钥签名，公钥验证
        - 私钥应严格保密，公钥可公开
        - 适用于微服务架构的令牌验证
    """
    if expires_delta is None:
        expires_delta = timedelta(minutes=30)

    now = datetime.now(timezone.utc)
    expire = now + expires_delta

    # 构建 JWT 载荷
    payload: dict[str, Any] = {
        "sub": str(user_id),  # 主题（用户标识）
        "type": "access",      # 令牌类型
        "iat": now,            # 签发时间
        "exp": expire,         # 过期时间
    }

    # 合并附加声明
    if additional_claims:
        payload.update(additional_claims)

    return jwt.encode(payload, private_key, algorithm=algorithm)


def create_refresh_token(
    user_id: int,
    private_key: str,
    algorithm: str = "RS256",
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    使用 RS256 非对称加密创建 JWT 刷新令牌。

    参数:
        user_id: 嵌入令牌的用户 ID
        private_key: RSA 私钥（用于签名）
        algorithm: JWT 算法（默认 RS256）
        expires_delta: 令牌有效期（默认 7 天）

    返回:
        str: 编码后的 JWT 刷新令牌字符串

    令牌轮换:
        刷新令牌用于获取新的访问令牌。每次使用后，
        旧的刷新令牌会被加入黑名单（Redis），
        同时签发新的刷新令牌，实现令牌轮换。

    安全考虑:
        - 刷新令牌有效期较长（默认 7 天）
        - 应存储在安全的客户端存储中
        - 支持单设备登录（轮换时废弃旧令牌）
    """
    if expires_delta is None:
        expires_delta = timedelta(days=7)

    now = datetime.now(timezone.utc)
    expire = now + expires_delta

    # 刷新令牌载荷（比访问令牌简单）
    payload: dict[str, Any] = {
        "sub": str(user_id),  # 主题（用户标识）
        "type": "refresh",     # 令牌类型
        "iat": now,            # 签发时间
        "exp": expire,         # 过期时间
    }

    return jwt.encode(payload, private_key, algorithm=algorithm)


def decode_token(
    token: str,
    public_key: str,
    algorithm: str = "RS256",
) -> dict[str, Any]:
    """
    使用 RS256 公钥解码并验证 JWT 令牌。

    参数:
        token: 待解码的 JWT 令牌
        public_key: RSA 公钥（用于验证签名）
        algorithm: JWT 算法（默认 RS256）

    返回:
        dict[str, Any]: 解码后的 JWT 载荷

    异常:
        jwt.ExpiredSignatureError: 令牌已过期
        jwt.InvalidTokenError: 令牌无效（签名错误、格式错误等）

    验证项目:
        - 签名有效性（使用公钥验证）
        - 过期时间（exp 声明）
        - 必需字段（exp, sub, type）
    """
    return jwt.decode(
        token,
        public_key,
        algorithms=[algorithm],
        options={"verify_signature": True, "require": ["exp", "sub", "type"]},
    )