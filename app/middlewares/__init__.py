"""
中间件注册模块。

本模块负责将所有中间件按正确顺序注册到 FastAPI 应用。

中间件执行顺序:
    中间件按照添加顺序的逆序执行（后添加的先执行）。
    请求流向: 外层 → 内层 → 路由
    响应流向: 路由 → 内层 → 外层

注册顺序（代码顺序）:
    1. RequestLoggingMiddleware (最外层)
    2. RequestIDMiddleware
    3. CORSMiddleware
    4. ExceptionCaptureMiddleware (最内层)

设计考虑:
    - 日志中间件在最外层，确保记录所有请求
    - Request ID 在日志之后注入，供日志使用
    - CORS 在业务逻辑之前处理预检请求
    - 异常捕获在最内层，捕获路由和业务异常
"""

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.middlewares.exception_capture import ExceptionCaptureMiddleware
from app.middlewares.request_id import RequestIDMiddleware
from app.middlewares.request_logging import RequestLoggingMiddleware

__all__ = ["register_middlewares"]


def register_middlewares(app: FastAPI) -> None:
    """
    按正确顺序注册所有中间件。

    参数:
        app: FastAPI 应用实例

    中间件执行顺序（从外到内）:
        1. RequestLoggingMiddleware - 请求/响应日志记录
        2. RequestIDMiddleware - 生成/提取请求追踪 ID
        3. CORSMiddleware - 处理跨域资源共享
        4. ExceptionCaptureMiddleware - 捕获未处理异常

    注意:
        中间件的添加顺序与执行顺序相反（栈结构）。
        后添加的中间件先处理请求，但后处理响应。
    """
    settings = get_settings()

    # 1. 请求日志中间件（最外层 - 记录所有请求）
    app.add_middleware(RequestLoggingMiddleware)

    # 2. 请求 ID 中间件（注入追踪 ID）
    app.add_middleware(RequestIDMiddleware)

    # 3. CORS 中间件（处理跨域请求）
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,  # 允许的源域名
        allow_credentials=settings.cors_allow_credentials,  # 允许携带凭证
        allow_methods=settings.cors_allow_methods,  # 允许的 HTTP 方法
        allow_headers=settings.cors_allow_headers,  # 允许的请求头
    )

    # 4. 异常捕获中间件（最内层 - 捕获路由异常）
    app.add_middleware(ExceptionCaptureMiddleware)
