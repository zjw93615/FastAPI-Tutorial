"""业务错误码常量模块。

本模块定义了应用程序中使用的所有业务错误码。

错误码分段规则:
    - 0: 成功
    - 1000-1999: 认证与授权相关
    - 2000-2999: 用户管理相关
    - 3000-3999: 角色与权限相关
    - 4000-4999: 文章管理相关
    - 5000-5999: 系统与基础设施相关

使用方式:
    from app.utils.error_codes import ErrorCode

    raise AppException(
        status_code=401,
        message="令牌已过期",
        code=ErrorCode.TOKEN_EXPIRED
    )

设计原则:
    - 错误码全局唯一
    - 按业务模块分段
    - 便于前端统一处理
    - 便于日志分析和监控
"""

__all__ = ["ErrorCode"]


class ErrorCode:
    """
    业务错误码定义类。

    按模块分段:
        - 0: 成功状态
        - 1000-1999: 认证与授权
        - 2000-2999: 用户管理
        - 3000-3999: 角色与权限
        - 4000-4999: 文章管理
        - 5000-5999: 系统与基础设施

    注意:
        错误码是整数类型，便于前端判断和国际化处理。
        消息内容应由前端根据错误码进行本地化展示。
    """

    # ==================== 成功状态 ====================
    SUCCESS = 0  # 操作成功

    # ==================== 认证与授权 (1000-1999) ====================
    INVALID_CREDENTIALS = 1001    # 用户名或密码错误
    TOKEN_EXPIRED = 1002          # 访问令牌已过期
    TOKEN_INVALID = 1003          # 令牌格式无效或签名错误
    TOKEN_MISSING = 1004          # 请求头中缺少令牌
    REFRESH_TOKEN_INVALID = 1005  # 刷新令牌无效或已被使用
    INSUFFICIENT_PERMISSIONS = 1006  # 权限不足
    USER_INACTIVE = 1007          # 用户账号已禁用
    USER_NOT_AUTHENTICATED = 1008  # 用户未认证

    # ==================== 用户管理 (2000-2999) ====================
    USER_NOT_FOUND = 2001         # 用户不存在
    USER_ALREADY_EXISTS = 2002    # 用户已存在
    USERNAME_TAKEN = 2003         # 用户名已被占用
    EMAIL_TAKEN = 2004            # 邮箱已被占用
    INVALID_PASSWORD = 2005       # 密码格式无效
    PASSWORD_TOO_WEAK = 2006      # 密码强度不足
    OLD_PASSWORD_INCORRECT = 2007  # 原密码错误

    # ==================== 角色与权限 (3000-3999) ====================
    ROLE_NOT_FOUND = 3001         # 角色不存在
    ROLE_ALREADY_EXISTS = 3002    # 角色已存在
    BUILTIN_ROLE_IMMUTABLE = 3003  # 内置角色不可修改
    PERMISSION_NOT_FOUND = 3004   # 权限不存在
    PERMISSION_ALREADY_EXISTS = 3005  # 权限已存在
    CANNOT_REMOVE_LAST_ADMIN = 3006  # 不能移除最后一个管理员

    # ==================== 文章管理 (4000-4999) ====================
    ARTICLE_NOT_FOUND = 4001      # 文章不存在
    ARTICLE_ACCESS_DENIED = 4002  # 无权访问该文章
    INVALID_ARTICLE_STATUS = 4003  # 文章状态无效

    # ==================== 系统与基础设施 (5000-5999) ====================
    DATABASE_ERROR = 5001         # 数据库操作错误
    REDIS_ERROR = 5002            # Redis 操作错误
    INTERNAL_SERVER_ERROR = 5003  # 服务器内部错误
    VALIDATION_ERROR = 5004       # 请求参数验证失败
    RESOURCE_NOT_FOUND = 5005     # 资源不存在
    CONFLICT_ERROR = 5006         # 资源冲突
    RATE_LIMIT_EXCEEDED = 5007    # 请求频率超限