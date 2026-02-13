"""
角色相关模式定义模块。

本模块定义了角色管理相关的请求和响应模式。

主要模式:
    - RoleCreate: 创建角色请求
    - RoleUpdate: 更新角色请求
    - RoleResponse: 角色响应
    - RoleWithPermissions: 带权限列表的角色响应
    - PermissionInfo: 权限简要信息

内置角色:
    - admin: 超级管理员（拥有所有权限）
    - user: 普通用户（基础权限）
"""

from datetime import datetime

from pydantic import BaseModel, Field

__all__ = [
    "RoleCreate",
    "RoleUpdate",
    "RoleResponse",
    "RoleWithPermissions",
    "PermissionInfo",
]


class PermissionInfo(BaseModel):
    """
    权限简要信息模式。

    用于角色响应中嵌套的权限列表。

    属性:
        id: 权限 ID
        code: 权限编码
        display_name: 显示名称
    """

    id: int
    code: str
    display_name: str

    model_config = {"from_attributes": True}


class RoleCreate(BaseModel):
    """
    创建角色请求模式。

    属性:
        name: 角色标识符（2-50 字符，唯一）
        display_name: 显示名称（用于界面展示）
        description: 角色描述（可选）
    """

    name: str = Field(..., min_length=2, max_length=50, description="角色标识符")
    display_name: str = Field(..., min_length=2, max_length=100, description="显示名称")
    description: str | None = Field(None, max_length=255, description="角色描述")


class RoleUpdate(BaseModel):
    """
    更新角色请求模式。

    支持部分更新。注意：角色标识符（name）创建后不可修改。

    属性:
        display_name: 显示名称（可选）
        description: 角色描述（可选）
    """

    display_name: str | None = Field(None, min_length=2, max_length=100, description="显示名称")
    description: str | None = Field(None, max_length=255, description="角色描述")


class RoleResponse(BaseModel):
    """
    角色响应模式。

    属性:
        id: 角色 ID
        name: 角色标识符
        display_name: 显示名称
        description: 角色描述
        is_builtin: 是否为内置角色（内置角色不可删除）
        created_at: 创建时间
    """

    id: int = Field(..., description="角色 ID")
    name: str = Field(..., description="角色标识符")
    display_name: str = Field(..., description="显示名称")
    description: str | None = Field(None, description="角色描述")
    is_builtin: bool = Field(..., description="是否为内置角色")
    created_at: datetime = Field(..., description="创建时间")

    model_config = {"from_attributes": True}


class RoleWithPermissions(RoleResponse):
    """
    带权限列表的角色响应模式。

    继承自 RoleResponse，额外包含该角色拥有的权限列表。

    属性:
        permissions: 权限列表
    """

    permissions: list[PermissionInfo] = Field(default_factory=list, description="权限列表")
