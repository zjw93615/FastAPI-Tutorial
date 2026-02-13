"""
请求日志中间件模块。

本模块提供 HTTP 请求/响应的日志记录功能。

主要功能:
    - 记录每个请求的方法、路径和客户端 IP
    - 记录响应状态码和处理耗时
    - 对慢请求进行警告标记

日志内容:
    请求日志: "[请求方法] [路径] from [客户端IP]"
    响应日志: "[请求方法] [路径] status=[状态码] duration=[耗时]s"

慢请求检测:
    - 耗时超过配置阈值（slow_request_threshold）的请求
    - 以 WARNING 级别记录，便于性能监控
"""

import time

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.config import get_settings
from app.utils.logging import logger

__all__ = ["RequestLoggingMiddleware"]


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    请求日志中间件。

    记录所有 HTTP 请求和响应的详细信息，用于监控和问题排查。

    记录内容:
        - 请求阶段: 方法、路径、客户端 IP
        - 响应阶段: 状态码、处理耗时
        - 慢请求: 超过阈值时以警告级别记录

    性能监控:
        - 自动计算请求处理耗时
        - 慢请求阈值可通过配置调整
        - 慢请求日志便于识别性能瓶颈
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        """
        记录请求和响应详情。

        参数:
            request: 传入的 HTTP 请求对象
            call_next: 下一个中间件或路由处理函数

        返回:
            Response: 原始响应对象（不做修改）

        处理流程:
            1. 记录请求开始时间
            2. 记录请求入站日志
            3. 调用后续处理器
            4. 计算处理耗时
            5. 记录响应日志（根据耗时选择日志级别）
        """
        # 记录请求开始时间
        start_time = time.time()

        # 记录请求入站信息
        client_ip = request.client.host if request.client else "unknown"
        logger.info(
            f"收到请求: {request.method} {request.url.path} "
            f"来自 {client_ip}"
        )

        # 处理请求
        response = await call_next(request)

        # 计算处理耗时
        duration = time.time() - start_time

        # 构建响应日志消息
        log_message = (
            f"完成请求: {request.method} {request.url.path} "
            f"状态码={response.status_code} 耗时={duration:.3f}s"
        )

        # 根据耗时选择日志级别
        settings = get_settings()
        if duration > settings.slow_request_threshold:
            # 慢请求，以警告级别记录
            logger.warning(f"慢请求警告: {log_message}")
        else:
            # 正常请求，以信息级别记录
            logger.info(log_message)

        return response