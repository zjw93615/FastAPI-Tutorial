"""
全局异常处理器模块。

本模块定义了 FastAPI 应用的全局异常处理器，确保所有异常都能被
捕获并转换为统一格式的 JSON 响应。

异常处理优先级（从高到低）:
    1. AppException: 自定义业务异常
    2. RequestValidationError: Pydantic 验证错误
    3. StarletteHTTPException: HTTP 异常（401/403/404 等）
    4. Exception: 未处理的通用异常

响应格式:
    所有异常响应都遵循统一的 JSON 格式:
    {
        "code": 40001,           # 业务错误码
        "message": "错误描述",    # 错误信息
        "data": null,            # 数据字段为空
        "request_id": "xxx",     # 请求追踪 ID
        "details": [...]         # 错误详情（验证错误时）
    }
"""

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.utils.error_codes import ErrorCode
from app.utils.exceptions import AppException
from app.utils.logging import logger
from app.utils.response import error_response

__all__ = ["register_exception_handlers"]


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """
    处理自定义业务异常。

    捕获所有 AppException 及其子类（如 AuthenticationError、
    NotFoundError 等），并转换为标准化的 JSON 响应。

    参数:
        request: FastAPI 请求对象
        exc: 自定义业务异常

    返回:
        JSONResponse: 包含错误详情的 JSON 响应
    """
    logger.warning(
        f"AppException: {exc.message} (code={exc.code}, path={request.url.path})"
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(
            message=exc.message,
            code=exc.code,
            details=exc.details,
        ),
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """
    处理 Pydantic 验证错误。

    当请求数据不符合 Schema 定义时触发。响应中包含详细的
    字段验证错误信息，方便客户端定位问题。

    参数:
        request: FastAPI 请求对象
        exc: Pydantic 验证异常

    返回:
        JSONResponse: 包含验证错误详情的响应（HTTP 422）

    响应示例:
        {
            "code": 42200,
            "message": "Request validation failed",
            "details": [
                {"loc": ["body", "email"], "msg": "value is not a valid email"}
            ]
        }
    """
    errors = exc.errors()
    logger.warning(f"Validation error on {request.url.path}: {errors}")

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response(
            message="Request validation failed",
            code=ErrorCode.VALIDATION_ERROR,
            details=errors,
        ),
    )


async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """
    处理 Starlette HTTP 异常。

    将标准 HTTP 异常转换为统一的 JSON 响应格式，并映射到
    对应的业务错误码。

    参数:
        request: FastAPI 请求对象
        exc: Starlette HTTP 异常

    返回:
        JSONResponse: 包含错误详情的响应

    HTTP 状态码映射:
        - 401 -> USER_NOT_AUTHENTICATED (用户未认证)
        - 403 -> INSUFFICIENT_PERMISSIONS (权限不足)
        - 404 -> RESOURCE_NOT_FOUND (资源不存在)
        - 409 -> CONFLICT_ERROR (资源冲突)
        - 其他 -> INTERNAL_SERVER_ERROR
    """
    logger.warning(
        f"HTTPException: status={exc.status_code}, detail={exc.detail}, "
        f"path={request.url.path}"
    )

    # HTTP 状态码到业务错误码的映射
    code_mapping = {
        401: ErrorCode.USER_NOT_AUTHENTICATED,
        403: ErrorCode.INSUFFICIENT_PERMISSIONS,
        404: ErrorCode.RESOURCE_NOT_FOUND,
        409: ErrorCode.CONFLICT_ERROR,
    }
    error_code = code_mapping.get(exc.status_code, ErrorCode.INTERNAL_SERVER_ERROR)

    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(
            message=exc.detail,
            code=error_code,
        ),
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    处理所有未捕获的异常。

    这是最后一道防线，捕获所有未被其他处理器处理的异常。
    为了安全，不向客户端暴露具体错误信息，但会记录详细日志。

    参数:
        request: FastAPI 请求对象
        exc: 通用异常

    返回:
        JSONResponse: 通用错误响应（HTTP 500）

    注意:
        - 生产环境中只返回 "Internal server error"
        - 详细错误信息仅记录到日志中
    """
    logger.error(
        f"Unhandled exception on {request.url.path}: {str(exc)}",
        exc_info=True,  # 记录完整的堆栈跟踪
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response(
            message="Internal server error",
            code=ErrorCode.INTERNAL_SERVER_ERROR,
        ),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    注册全局异常处理器。

    在 FastAPI 应用启动时调用，注册所有异常处理器。
    处理器的注册顺序决定了异常匹配的优先级。

    参数:
        app: FastAPI 应用实例

    注册的处理器:
        1. AppException -> app_exception_handler
        2. RequestValidationError -> validation_exception_handler
        3. StarletteHTTPException -> http_exception_handler
        4. Exception -> generic_exception_handler (兜底)
    """
    app.add_exception_handler(AppException, app_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)

    logger.info("Global exception handlers registered")
