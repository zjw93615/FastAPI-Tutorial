"""
认证相关模式定义模块。

本模块定义了用户认证流程中使用的请求和响应模式。

主要模式:
    - LoginRequest: 用户登录请求
    - RegisterRequest: 用户注册请求
    - TokenResponse: JWT 令牌响应
    - RefreshRequest: 令牌刷新请求

认证流程:
    1. 用户注册（RegisterRequest）
    2. 用户登录（LoginRequest）→ 获取令牌（TokenResponse）
    3. 令牌刷新（RefreshRequest）→ 获取新令牌（TokenResponse）
"""

from pydantic import BaseModel, EmailStr, Field

__all__ = [
    "LoginRequest",
    "RegisterRequest",
    "TokenResponse",
    "RefreshRequest",
]


class LoginRequest(BaseModel):
    """
    用户登录请求模式。

    属性:
        username: 用户名（3-50 字符）
        password: 密码（6-50 字符）

    验证规则:
        - 用户名长度限制：3-50 字符
        - 密码长度限制：6-50 字符
    """

    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="用户名",
        examples=["zhangsan"],
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=50,
        description="密码",
        examples=["password123"],
    )


class RegisterRequest(BaseModel):
    """
    用户注册请求模式。

    属性:
        username: 用户名（3-50 字符，需唯一）
        email: 邮箱地址（需唯一）
        password: 密码（6-50 字符）

    验证规则:
        - 用户名长度限制：3-50 字符
        - 邮箱格式验证（EmailStr 自动验证）
        - 密码长度限制：6-50 字符
    """

    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="用户名",
        examples=["zhangsan"],
    )
    email: EmailStr = Field(
        ...,
        description="邮箱地址",
        examples=["zhangsan@example.com"],
    )
    password: str = Field(
        ...,
        min_length=6,
        max_length=50,
        description="密码",
        examples=["password123"],
    )


class TokenResponse(BaseModel):
    """
    JWT 令牌响应模式。

    登录或刷新令牌成功后返回。

    属性:
        access_token: 访问令牌（用于 API 认证）
        refresh_token: 刷新令牌（用于获取新的访问令牌）
        token_type: 令牌类型（固定为 "bearer"）
        expires_in: 访问令牌有效期（秒）

    使用说明:
        客户端应在请求头中携带访问令牌:
        Authorization: Bearer <access_token>
    """

    access_token: str = Field(..., description="JWT 访问令牌")
    refresh_token: str = Field(..., description="JWT 刷新令牌")
    token_type: str = Field(default="bearer", description="令牌类型")
    expires_in: int = Field(..., description="访问令牌有效期（秒）")


class RefreshRequest(BaseModel):
    """
    令牌刷新请求模式。

    用于获取新的访问令牌和刷新令牌。

    属性:
        refresh_token: 当前的刷新令牌

    令牌轮换:
        每次刷新后，旧的刷新令牌将被加入黑名单，
        同时签发新的令牌对（访问令牌 + 刷新令牌）。
    """

    refresh_token: str = Field(..., description="JWT 刷新令牌")