"""
通用模式定义模块。

本模块定义了 API 响应和分页相关的通用 Pydantic 模式。

主要模式:
    - ResponseModel: 统一的 API 响应包装器
    - PaginatedData: 分页数据包装器
    - PaginationParams: 分页查询参数

设计原则:
    - 使用泛型支持任意数据类型
    - 标准化响应格式便于前端统一处理
    - 分页元数据完整支持前端分页组件
"""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

__all__ = ["ResponseModel", "PaginatedData", "PaginationParams"]

# 泛型类型变量，用于支持任意数据类型
T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """
    通用 API 响应模型。

    用于包装所有 API 响应，确保格式统一。

    属性:
        code: 业务状态码（0 表示成功，非 0 表示失败）
        message: 响应消息（成功或错误提示）
        data: 响应数据（泛型，可为任意类型）
        request_id: 请求追踪 ID（用于问题排查）

    示例:
        {
            "code": 0,
            "message": "操作成功",
            "data": {"id": 1, "name": "张三"},
            "request_id": "550e8400-e29b-41d4-a716-446655440000"
        }
    """

    code: int = Field(..., description="业务状态码（0=成功）")
    message: str = Field(..., description="响应消息")
    data: T | None = Field(None, description="响应数据")
    request_id: str | None = Field(None, description="请求追踪 ID")


class PaginationMetadata(BaseModel):
    """
    分页元数据模型。

    包含分页所需的所有信息，便于前端分页组件使用。

    属性:
        page: 当前页码（从 1 开始）
        page_size: 每页条数
        total: 数据总条数
        total_pages: 总页数
        has_next: 是否有下一页
        has_prev: 是否有上一页
    """

    page: int = Field(..., description="当前页码", ge=1)
    page_size: int = Field(..., description="每页条数", ge=1)
    total: int = Field(..., description="数据总条数", ge=0)
    total_pages: int = Field(..., description="总页数", ge=0)
    has_next: bool = Field(..., description="是否有下一页")
    has_prev: bool = Field(..., description="是否有上一页")


class PaginatedData(BaseModel, Generic[T]):
    """
    分页数据包装模型。

    将分页数据和分页元数据组合在一起。

    属性:
        items: 当前页的数据列表
        pagination: 分页元数据

    示例:
        {
            "items": [{"id": 1}, {"id": 2}],
            "pagination": {
                "page": 1,
                "page_size": 20,
                "total": 100,
                "total_pages": 5,
                "has_next": true,
                "has_prev": false
            }
        }
    """

    items: list[T] = Field(..., description="数据列表")
    pagination: PaginationMetadata = Field(..., description="分页元数据")


class PaginationParams(BaseModel):
    """
    分页查询参数模型。

    用于接收 API 请求中的分页参数。

    属性:
        page: 页码（默认 1，最小 1）
        page_size: 每页条数（默认 20，范围 1-100）

    使用方式:
        @router.get("/users")
        async def list_users(
            pagination: PaginationParams = Depends()
        ):
            ...
    """

    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页条数")