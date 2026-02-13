"""
自定义异常层级模块。

本模块定义了应用程序使用的自定义异常类层级结构。

异常层级:
    AppException (基类)
    ├── AuthenticationException (401)
    ├── AuthorizationException (403)
    ├── NotFoundException (404)
    ├── ConflictException (409)
    ├── ValidationException (422)
    └── InternalServerException (500)

设计原则:
    - 所有业务异常继承自 AppException
    - 每个异常类对应特定的 HTTP 状态码
    - 包含业务错误码便于前端处理
    - 支持附加详细信息用于调试

使用方式:
    from app.utils.exceptions import NotFoundException
    from app.utils.error_codes import ErrorCode

    raise NotFoundException(
        message="用户不存在",
        code=ErrorCode.USER_NOT_FOUND,
        details={"user_id": 123}
    )
"""

from typing import Any, Optional

from app.utils.error_codes import ErrorCode

__all__ = [
    "AppException",
    "AuthenticationException",
    "AuthorizationException",
    "NotFoundException",
    "ConflictException",
    "ValidationException",
    "InternalServerException",
]


class AppException(Exception):
    """
    应用异常基类。

    所有业务异常都应继承此类。

    属性:
        message: 人类可读的错误消息
        code: 业务错误码（用于前端判断）
        status_code: HTTP 状态码
        details: 附加的错误详情（可选）
    """

    def __init__(
        self,
        message: str = "发生错误",
        code: int = ErrorCode.INTERNAL_SERVER_ERROR,
        status_code: int = 500,
        details: Optional[Any] = None,
    ):
        """
        初始化应用异常。

        参数:
            message: 人类可读的错误消息
            code: 业务错误码
            status_code: HTTP 状态码
            details: 附加的错误详情
        """
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details


class AuthenticationException(AppException):
    """
    认证异常。

    当用户认证失败时抛出此异常。

    场景: 用户名/密码错误、令牌过期/无效
    HTTP 状态码: 401 Unauthorized
    """

    def __init__(
        self,
        message: str = "认证失败",
        code: int = ErrorCode.INVALID_CREDENTIALS,
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=401,
            details=details,
        )


class AuthorizationException(AppException):
    """
    授权异常。

    当用户权限不足时抛出此异常。

    场景: 访问未授权资源、执行未授权操作
    HTTP 状态码: 403 Forbidden
    """

    def __init__(
        self,
        message: str = "权限不足",
        code: int = ErrorCode.INSUFFICIENT_PERMISSIONS,
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=403,
            details=details,
        )


class NotFoundException(AppException):
    """
    资源不存在异常。

    当请求的资源不存在时抛出此异常。

    场景: 用户/文章/角色不存在
    HTTP 状态码: 404 Not Found
    """

    def __init__(
        self,
        message: str = "资源不存在",
        code: int = ErrorCode.RESOURCE_NOT_FOUND,
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=404,
            details=details,
        )


class ConflictException(AppException):
    """
    资源冲突异常。

    当操作与现有资源冲突时抛出此异常。

    场景: 用户名/邮箱/角色名重复
    HTTP 状态码: 409 Conflict
    """

    def __init__(
        self,
        message: str = "资源冲突",
        code: int = ErrorCode.CONFLICT_ERROR,
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=409,
            details=details,
        )


class ValidationException(AppException):
    """
    验证异常。

    当请求参数验证失败时抛出此异常。

    场景: 必填字段缺失、格式错误、业务规则验证失败
    HTTP 状态码: 422 Unprocessable Entity
    """

    def __init__(
        self,
        message: str = "验证失败",
        code: int = ErrorCode.VALIDATION_ERROR,
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=422,
            details=details,
        )


class InternalServerException(AppException):
    """
    内部服务器异常。

    当发生未预期的服务器错误时抛出此异常。

    场景: 数据库连接失败、第三方服务异常、程序逻辑错误
    HTTP 状态码: 500 Internal Server Error
    """

    def __init__(
        self,
        message: str = "服务器内部错误",
        code: int = ErrorCode.INTERNAL_SERVER_ERROR,
        details: Optional[Any] = None,
    ):
        super().__init__(
            message=message,
            code=code,
            status_code=500,
            details=details,
        )
