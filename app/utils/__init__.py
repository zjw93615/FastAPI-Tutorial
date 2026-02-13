"""
工具模块包。

本包提供应用程序所需的各类工具函数和辅助类。

模块组成:
    - context: 上下文变量管理（请求追踪、用户识别）
    - security: 安全工具（密码哈希、JWT 令牌）
    - error_codes: 业务错误码定义
    - exceptions: 自定义异常层级
    - logging: 结构化日志配置
    - response: 统一响应格式构建器

设计原则:
    - 高内聚低耦合：每个模块专注单一职责
    - 可重用性：工具函数可在整个应用中复用
    - 统一规范：确保全应用遵循相同的约定

使用示例:
    # 安全工具
    from app.utils.security import hash_password, verify_password
    
    # 异常处理
    from app.utils.exceptions import NotFoundException
    from app.utils.error_codes import ErrorCode
    
    # 响应构建
    from app.utils.response import success_response, paginated_response
    
    # 日志记录
    from app.utils.logging import logger
"""
