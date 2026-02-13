"""统一 API 响应构建器模块。

本模块提供标准化的 API 响应格式构建函数。

主要功能:
    - 成功响应构建
    - 错误响应构建
    - 分页响应构建

响应格式:
    所有 API 响应遵循统一格式:
    {
        "code": 0,              // 业务状态码（0=成功）
        "message": "Success",   // 提示消息
        "data": {...},          // 响应数据
        "request_id": "uuid"    // 请求追踪 ID
    }

分页响应格式:
    {
        "code": 0,
        "message": "Success",
        "data": {
            "items":([...),
            "pagination": {
                "page": 1,
                "page_size": 20,
                "total": 100,
                "total_pages": 5,
                "has_next": true,
                "has_prev": false
            }
        },
        "request_id": "uuid"
    }
"""

from typing import Any, Optional

from app.utils.context import get_request_id
from app.utils.error_codes import ErrorCode

__all__ = ["success_response", "error_response", "paginated_response"]


def success_response(
    data: Any = None,
    message: str = "操作成功",
    code: int = ErrorCode.SUCCESS,
) -> dict[str, Any]:
    """
    构建成功响应。

    参数:
        data: 响应数据（任意类型）
        message: 成功提示消息
        code: 业务状态码（默认 0 表示成功）

    返回:
        dict: 标准化的成功响应字典

    示例:
        >>> success_response({"id": 1, "name": "张三"})
        {
            "code": 0,
            "message": "操作成功",
            "data": {"id": 1, "name": "张三"},
            "request_id": "uuid-string"
        }
    """
    return {
        "code": code,
        "message": message,
        "data": data,
        "request_id": get_request_id(),
    }


def error_response(
    message: str,
    code: int,
    details: Optional[Any] = None,
) -> dict[str, Any]:
    """
    构建错误响应。

    参数:
        message: 错误提示消息
        code: 业务错误码
        details: 附加的错误详情（可选）

    返回:
        dict: 标准化的错误响应字典

    示例:
        >>> error_response("用户不存在", ErrorCode.USER_NOT_FOUND)
        {
            "code": 2001,
            "message": "用户不存在",
            "data": null,
            "request_id": "uuid-string"
        }
    """
    response: dict[str, Any] = {
        "code": code,
        "message": message,
        "data": None,
        "request_id": get_request_id(),
    }

    # 仅在有详情时添加 details 字段
    if details is not None:
        response["details"] = details

    return response


def paginated_response(
    items: list[Any],
    total: int,
    page: int,
    page_size: int,
    message: str = "操作成功",
) -> dict[str, Any]:
    """
    构建分页响应。

    参数:
        items: 当前页的数据列表
        total: 数据总条数
        page: 当前页码（从 1 开始）
        page_size: 每页条数
        message: 成功提示消息

    返回:
        dict: 包含分页元数据的标准化响应字典

    分页元数据:
        - page: 当前页码
        - page_size: 每页条数
        - total: 总条数
        - total_pages: 总页数
        - has_next: 是否有下一页
        - has_prev: 是否有上一页

    计算逻辑:
        total_pages = ceil(total / page_size)
        has_next = page < total_pages
        has_prev = page > 1
    """
    # 计算总页数（向上取整）
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0

    return {
        "code": ErrorCode.SUCCESS,
        "message": message,
        "data": {
            "items": items,
            "pagination": {
                "page": page,           # 当前页码
                "page_size": page_size,  # 每页条数
                "total": total,          # 总条数
                "total_pages": total_pages,  # 总页数
                "has_next": page < total_pages,  # 是否有下一页
                "has_prev": page > 1,    # 是否有上一页
            },
        },
        "request_id": get_request_id(),
    }