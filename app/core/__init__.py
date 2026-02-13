"""
核心模块。

本模块包含应用的核心功能组件。

子模块:
    - exception_handlers: 全局异常处理器

导出:
    - register_exception_handlers: 注册异常处理器函数
"""

from app.core.exception_handlers import register_exception_handlers

__all__ = ["register_exception_handlers"]
