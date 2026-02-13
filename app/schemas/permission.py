"""
权限相关模式定义模块。

本模块定义了权限管理相关的请求和响应模式。

主要模式:
    - PermissionCreate: 创建权限请求
    - PermissionResponse: 权限响应
    - PermissionAssign: 权限分配请求

权限编码规范:
    格式: "资源:操作"
    示例: "article:create", "user:delete", "role:assign"
"""

from datetime import datetime

from pydantic import BaseModel, Field

__all__ = [
    "PermissionCreate",
    "PermissionUpdate",
    "PermissionResponse",
    "PermissionAssign",
]


class PermissionCreate(BaseModel):
    """
    创建权限请求模式。

    权限编码应遵循 "资源:操作" 的命名规范。

    属性:
        code: 权限编码（3-100 字符，格式: resource:action）
        display_name: 显示名称（用于界面展示）
        description: 权限描述（可选）
    """

    code: str = Field(..., min_length=3, max_length=100, description="权限编码（资源:操作）")
    display_name: str = Field(..., min_length=2, max_length=100, description="显示名称")
    description: str | None = Field(None, max_length=255, description="权限描述")


class PermissionUpdate(BaseModel):
    """
    更新权限请求模式。

    支持部分更新，只需提供要修改的字段。

    属性:
        code: 权限编码（可选）
        display_name: 显示名称（可选）
        description: 权限描述（可选）
    """

    code: str | None = Field(None, min_length=3, max_length=100, description="权限编码（资源:操作）")
    display_name: str | None = Field(None, min_length=2, max_length=100, description="显示名称")
    description: str | None = Field(None, max_length=255, description="权限描述")


class PermissionResponse(BaseModel):
    """
    权限响应模式。

    属性:
        id: 权限 ID
        code: 权限编码
        display_name: 显示名称
        description: 权限描述
        created_at: 创建时间
    """

    id: int = Field(..., description="权限 ID")
    code: str = Field(..., description="权限编码")
    display_name: str = Field(..., description="显示名称")
    description: str | None = Field(None, description="权限描述")
    created_at: datetime = Field(..., description="创建时间")

    model_config = {"from_attributes": True}


class PermissionAssign(BaseModel):
    """
    权限分配请求模式。

    用于批量为角色分配权限。

    属性:
        permission_ids: 要分配的权限 ID 列表（至少 1 个）
    """

    permission_ids: list[int] = Field(..., min_length=1, description="权限 ID 列表")
