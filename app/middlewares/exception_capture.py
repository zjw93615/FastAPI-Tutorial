"""
异常捕获中间件模块。

本模块提供全局异常处理功能，确保所有异常都返回标准化的错误响应。

主要功能:
    - 捕获业务异常（AppException）并返回结构化错误
    - 捕获未处理的系统异常并返回 500 错误
    - 记录异常日志便于问题排查

异常处理策略:
    - AppException: 已知业务异常，返回对应的错误码和消息
    - Exception: 未知系统异常，返回通用的内部服务器错误

响应格式:
    所有错误响应遵循统一格式:
    {
        "code": "ERROR_CODE",
        "message": "错误描述",
        "data": null,
        "details": {...}  // 可选的详细信息
    }
"""

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.utils.error_codes import ErrorCode
from app.utils.exceptions import AppException
from app.utils.logging import logger
from app.utils.response import error_response

__all__ = ["ExceptionCaptureMiddleware"]


class ExceptionCaptureMiddleware(BaseHTTPMiddleware):
    """
    异常捕获中间件。

    作为请求处理管道的最外层防线，捕获所有未处理的异常并转换为标准化响应。

    异常分类:
        1. AppException: 业务异常
           - 由应用代码主动抛出
           - 包含明确的错误码和消息
           - 以 WARNING 级别记录

        2. Exception: 系统异常
           - 未预期的程序错误
           - 返回通用的 500 错误
           - 以 ERROR 级别记录（含堆栈）

    日志策略:
        - 业务异常: 仅记录消息，不记录堆栈
        - 系统异常: 记录完整堆栈，便于调试
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        """
        捕获异常并返回标准化的错误响应。

        参数:
            request: 传入的 HTTP 请求对象
            call_next: 下一个中间件或路由处理函数

        返回:
            JSONResponse: 包含错误信息的 JSON 响应

        处理流程:
            1. 尝试执行后续处理器
            2. 如果是 AppException，返回业务错误响应
            3. 如果是其他异常，返回系统错误响应
            4. 记录相应级别的日志
        """
        try:
            return await call_next(request)
        except AppException as exc:
            # 业务异常 - 已知的错误情况
            logger.warning(
                f"业务异常: {exc.message} (错误码={exc.code})",
                exc_info=False,  # 不记录堆栈，因为是预期的错误
            )
            return JSONResponse(
                status_code=exc.status_code,
                content=error_response(
                    message=exc.message,
                    code=exc.code,
                    details=exc.details,
                ),
            )
        except Exception as exc:
            # 系统异常 - 未预期的错误
            logger.error(
                f"系统异常: {str(exc)}",
                exc_info=True,  # 记录完整堆栈，便于调试
            )
            return JSONResponse(
                status_code=500,
                content=error_response(
                    message="服务器内部错误",
                    code=ErrorCode.INTERNAL_SERVER_ERROR,
                ),
            )