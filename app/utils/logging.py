"""
结构化日志配置模块。

本模块使用 Loguru 库配置应用程序的日志系统。

主要功能:
    - 结构化日志输出（JSON 或文本格式）
    - 自动注入请求上下文（Request ID、User ID）
    - 控制台和文件日志输出
    - 日志轮转和压缩归档
    - 拦截标准库日志

日志格式（JSON 模式）:
    {
        "timestamp": "2024-01-01 12:00:00.000",
        "level": "INFO",
        "request_id": "uuid-string",
        "user_id": 123,
        "module": "app.services.user",
        "function": "create_user",
        "line": 42,
        "message": "用户创建成功"
    }

配置选项:
    - log_level: 日志级别（DEBUG/INFO/WARNING/ERROR）
    - log_format: 输出格式（json/text）
    - log_rotation: 轮转阈值（如 "500 MB"）
    - log_retention: 保留时间（如 "7 days"）
"""

import logging
import sys
from pathlib import Path
from typing import Any

from loguru import logger

from app.utils.context import get_request_id, get_user_id

__all__ = ["configure_logging", "logger"]


def _patcher(record: dict[str, Any]) -> None:
    """
    向日志记录注入上下文变量。

    参数:
        record: Loguru 日志记录字典

    注入内容:
        - request_id: 当前请求的追踪 ID
        - user_id: 当前认证用户的 ID
    """
    record["extra"]["request_id"] = get_request_id() or "N/A"
    record["extra"]["user_id"] = get_user_id() or "N/A"


class InterceptHandler(logging.Handler):
    """
    标准库日志拦截处理器。

    将标准库 logging 模块的日志调用重定向到 Loguru。

    用途:
        第三方库（如 SQLAlchemy、uvicorn）使用标准库 logging，
        此处理器可以统一捕获这些日志并通过 Loguru 输出。
    """

    def emit(self, record: logging.LogRecord) -> None:
        """将标准库日志记录通过 Loguru 输出。"""
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame, depth = logging.currentframe(), 2
        while frame and frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )


def configure_logging(
    log_level: str = "INFO",
    log_format: str = "json",
    log_rotation: str = "500 MB",
    log_retention: str = "7 days",
    console_enabled: bool = True,
    file_enabled: bool = True,
) -> None:
    """
    配置 Loguru 日志系统。

    参数:
        log_level: 最低日志级别（DEBUG/INFO/WARNING/ERROR/CRITICAL）
        log_format: 日志格式（'json' 或 'text'）
        log_rotation: 日志轮转阈值（如 "500 MB"、"1 day"）
        log_retention: 日志保留时间（如 "7 days"、"1 month"）
        console_enabled: 是否启用控制台输出
        file_enabled: 是否启用文件输出

    配置步骤:
        1. 移除默认处理器
        2. 应用上下文变量注入器
        3. 添加控制台处理器（可选）
        4. 添加文件处理器（可选）
        5. 拦截标准库日志
    """
    # 移除 Loguru 默认处理器
    logger.remove()

    # 应用上下文变量注入器（Request ID、User ID）
    logger = logger.patch(_patcher)

    # ==================== 控制台处理器 ====================
    if console_enabled:
        if log_format == "json":
            console_format = (
                "{{\"timestamp\": \"{time:YYYY-MM-DD HH:mm:ss.SSS}\", "
                "\"level\": \"{level}\", "
                "\"request_id\": \"{extra[request_id]}\", "
                "\"user_id\": \"{extra[user_id]}\", "
                "\"module\": \"{name}\", "
                "\"function\": \"{function}\", "
                "\"line\": {line}, "
                "\"message\": \"{message}\"}}"
            )
        else:
            console_format = (
                "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                "<level>{level: <8}</level> | "
                "<cyan>{extra[request_id]}</cyan> | "
                "<yellow>{extra[user_id]}</yellow> | "
                "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
                "<level>{message}</level>"
            )

        logger.add(
            sys.stdout,
            format=console_format,
            level=log_level,
            colorize=(log_format != "json"),
        )

    # ==================== 文件处理器 ====================
    if file_enabled:
        # 确保日志目录存在
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)

        # 根据格式配置文件日志模板
        if log_format == "json":
            file_format = (
                "{{\"timestamp\": \"{time:YYYY-MM-DD HH:mm:ss.SSS}\", "
                "\"level\": \"{level}\", "
                "\"request_id\": \"{extra[request_id]}\", "
                "\"user_id\": \"{extra[user_id]}\", "
                "\"module\": \"{name}\", "
                "\"function\": \"{function}\", "
                "\"line\": {line}, "
                "\"message\": \"{message}\"}}"
            )
        else:
            file_format = (
                "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
                "{level: <8} | "
                "{extra[request_id]} | "
                "{extra[user_id]} | "
                "{name}:{function}:{line} - {message}"
            )

        # 添加文件处理器（支持轮转和压缩）
        logger.add(
            log_dir / "app_{time:YYYY-MM-DD}.log",  # 按日期分割日志文件
            format=file_format,
            level=log_level,
            rotation=log_rotation,   # 达到阈值后轮转
            retention=log_retention,  # 超过保留期后删除
            compression="zip",        # 归档压缩格式
            encoding="utf-8",
        )

    # ==================== 拦截标准库日志 ====================
    # 将标准库 logging 重定向到 Loguru
    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)

    # 拦截 uvicorn 的日志处理器
    for noisy_logger in ["uvicorn", "uvicorn.access", "uvicorn.error"]:
        logging.getLogger(noisy_logger).handlers = [InterceptHandler()]

    # 记录日志系统配置完成
    logger.info(
        f"日志系统配置完成: 级别={log_level}, 格式={log_format}, "
        f"控制台={console_enabled}, 文件={file_enabled}"
    )
