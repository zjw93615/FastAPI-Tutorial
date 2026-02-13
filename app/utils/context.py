"""
上下文变量模块。

本模块提供跨异步边界的请求追踪功能。

主要功能:
    - 存储请求级别的上下文信息
    - 支持异步任务间的上下文传递
    - 为日志和审计提供追踪标识

上下文变量:
    - request_id_var: 请求 ID（用于链路追踪）
    - user_id_var: 当前用户 ID（用于审计日志）

使用场景:
    - 日志记录时自动附加请求 ID
    - 数据库操作时获取当前用户 ID
    - 分布式追踪系统的上下文传递

技术说明:
    使用 Python 3.7+ 的 contextvars 模块，该模块原生支持
    asyncio 的协程上下文隔离，确保并发请求之间互不干扰。
"""

from contextvars import ContextVar
from typing import Optional

__all__ = ["request_id_var", "user_id_var", "get_request_id", "get_user_id"]


# ==================== 上下文变量定义 ====================

# 请求 ID 上下文变量
# 用于分布式追踪，在请求入口处设置，贯穿整个请求处理流程
request_id_var: ContextVar[Optional[str]] = ContextVar("request_id", default=None)

# 用户 ID 上下文变量
# 用于审计日志，在认证成功后设置
user_id_var: ContextVar[Optional[int]] = ContextVar("user_id", default=None)


# ==================== 上下文访问函数 ====================

def get_request_id() -> Optional[str]:
    """
    从上下文获取当前请求 ID。

    返回:
        Optional[str]: 请求 ID，未设置时返回 None

    用途:
        - 日志记录时附加请求 ID
        - 调用外部服务时传递追踪 ID
        - 错误报告时关联请求信息
    """
    return request_id_var.get()


def get_user_id() -> Optional[int]:
    """
    从上下文获取当前用户 ID。

    返回:
        Optional[int]: 用户 ID，未认证时返回 None

    用途:
        - 审计日志记录
        - 数据库操作的创建者/修改者字段
        - 多租户数据隔离
    """
    return user_id_var.get()