"""
请求 ID 中间件模块。

本模块提供请求追踪功能，为每个请求分配唯一标识符。

主要功能:
    - 从请求头提取或生成唯一的请求 ID
    - 将请求 ID 存储到上下文变量中
    - 在响应头中返回请求 ID

用途:
    - 分布式系统请求链路追踪
    - 日志关联分析
    - 问题排查和调试

请求 ID 规范:
    - 请求头名称: X-Request-ID
    - 格式: UUID v4（如 "550e8400-e29b-41d4-a716-446655440000"）
    - 如果客户端传入，则沿用；否则自动生成
"""

import uuid

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.utils.context import request_id_var

__all__ = ["RequestIDMiddleware"]


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    请求 ID 中间件。

    在请求处理管道中注入请求 ID，用于跨服务的请求追踪。

    工作流程:
        1. 检查请求头中是否存在 X-Request-ID
        2. 如果存在则使用客户端提供的 ID
        3. 如果不存在则生成新的 UUID v4
        4. 将 ID 存储到 contextvars 供异步代码访问
        5. 在响应头中添加 X-Request-ID

    应用场景:
        - 微服务调用链追踪（传递 Request ID）
        - 日志聚合分析（按 Request ID 关联日志）
        - 用户问题排查（用户可提供 Request ID）
    """

    # 请求 ID 的 HTTP 头名称
    REQUEST_ID_HEADER = "X-Request-ID"

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        """
        处理请求并注入请求 ID。

        参数:
            request: 传入的 HTTP 请求对象
            call_next: 下一个中间件或路由处理函数

        返回:
            Response: 包含 X-Request-ID 头的响应对象

        处理逻辑:
            1. 尝试从请求头获取 Request ID
            2. 如果不存在，生成新的 UUID
            3. 将 ID 存储到上下文变量
            4. 调用后续处理器
            5. 在响应头中注入 Request ID
        """
        # 提取或生成请求 ID
        request_id = request.headers.get(self.REQUEST_ID_HEADER)
        if not request_id:
            # 生成新的 UUID v4 作为请求 ID
            request_id = str(uuid.uuid4())

        # 存储到上下文变量，供其他模块（如日志）访问
        request_id_var.set(request_id)

        # 继续处理请求
        response = await call_next(request)

        # 将请求 ID 注入响应头，便于客户端追踪
        response.headers[self.REQUEST_ID_HEADER] = request_id

        return response