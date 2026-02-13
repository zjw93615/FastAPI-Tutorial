"""
用户相关模式定义模块。

本模块定义了用户管理相关的请求和响应模式。

主要模式:
    - UserResponse: 用户信息响应
    - UserUpdateRequest: 用户资料更新请求
    - PasswordChangeRequest: 密码修改请求

安全说明:
    - UserResponse 不包含密码哈希等敏感信息
    - 密码修改需要验证原密码
"""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

__all__ = [
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserUpdateRequest",
    "PasswordChangeRequest",
]


class UserCreate(BaseModel):
    """
    创建用户请求模式。

    属性:
        username: 用户名（3-50 字符，唯一）
        email: 邮箱地址（唯一）
        password: 密码（6-50 字符）
        is_active: 是否激活（默认 True）
    """

    username: str = Field(..., min_length=3, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱地址")
    password: str = Field(..., min_length=6, max_length=50, description="密码")
    is_active: bool = Field(default=True, description="是否激活")


class UserUpdate(BaseModel):
    """
    更新用户请求模式。

    支持部分更新，只需提供要修改的字段。

    属性:
        username: 新用户名（可选）
        email: 新邮箱地址（可选）
        is_active: 激活状态（可选）
        avatar: 头像 URL（可选）
    """

    username: str | None = Field(None, min_length=3, max_length=50, description="用户名")
    email: EmailStr | None = Field(None, description="邮箱地址")
    is_active: bool | None = Field(None, description="是否激活")
    avatar: str | None = Field(None, max_length=255, description="头像 URL")


class UserResponse(BaseModel):
    """
    用户信息响应模式。

    用于返回用户的公开信息，不包含敏感数据。

    属性:
        id: 用户 ID
        username: 用户名
        email: 邮箱地址
        is_active: 账号是否激活
        avatar: 头像 URL（可选）
        created_at: 账号创建时间

    注意:
        此模式不包含密码哈希等敏感信息。
        使用 from_attributes=True 支持从 ORM 模型直接转换。
    """

    id: int = Field(..., description="用户 ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱地址")
    is_active: bool = Field(..., description="账号是否激活")
    avatar: str | None = Field(None, description="头像 URL")
    created_at: datetime = Field(..., description="账号创建时间")

    model_config = {"from_attributes": True}


class UserUpdateRequest(BaseModel):
    """
    用户资料更新请求模式。

    支持部分更新，只需提供要修改的字段。

    属性:
        email: 新邮箱地址（可选）
        avatar: 新头像 URL（可选，最大 255 字符）

    使用说明:
        只需传入要修改的字段，未传入的字段保持不变。
    """

    email: EmailStr | None = Field(
        None,
        description="新邮箱地址",
        examples=["newemail@example.com"],
    )
    avatar: str | None = Field(
        None,
        max_length=255,
        description="头像 URL",
        examples=["https://example.com/avatar.jpg"],
    )


class PasswordChangeRequest(BaseModel):
    """
    密码修改请求模式。

    用户修改密码时需要提供原密码进行验证。

    属性:
        old_password: 原密码（6-50 字符）
        new_password: 新密码（6-50 字符）

    安全说明:
        - 必须提供正确的原密码
        - 新密码需满足最小长度要求
        - 修改成功后所有现有令牌仍然有效
    """

    old_password: str = Field(
        ...,
        min_length=6,
        max_length=50,
        description="原密码",
    )
    new_password: str = Field(
        ...,
        min_length=6,
        max_length=50,
        description="新密码",
    )