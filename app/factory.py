"""
FastAPI 应用工厂模块。

本模块实现了工厂模式（Factory Pattern）来创建和配置 FastAPI 应用实例。
使用工厂模式的优势：
1. 集中管理应用配置和初始化逻辑
2. 便于测试（可以创建独立的测试应用实例）
3. 支持不同环境的配置（开发、测试、生产）
4. 清晰的模块化结构

应用初始化流程：
    1. 创建 FastAPI 实例（配置元数据和生命周期管理器）
    2. 配置 CORS 跨域资源共享中间件
    3. 注册自定义中间件（按 LIFO 顺序执行）
    4. 注册全局异常处理器
    5. 挂载 API 路由器
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import settings
from app.core.exception_handlers import register_exception_handlers
from app.lifespan import lifespan
from app.middlewares.exception_capture import ExceptionCaptureMiddleware
from app.middlewares.request_logging import RequestLoggingMiddleware
from app.middlewares.request_id import RequestIDMiddleware
from app.routes import article, auth, health, permission, role, user


def create_app() -> FastAPI:
    """
    创建并配置 FastAPI 应用实例。

    此函数是应用的核心工厂函数，负责完成所有初始化工作。
    遵循单一职责原则，将不同类型的配置分离到各自的模块中。

    Returns:
        FastAPI: 完全配置好的 FastAPI 应用实例

    配置项说明:
        - title: API 文档标题
        - version: API 版本号
        - description: API 描述信息
        - docs_url: Swagger UI 路径（生产环境禁用）
        - redoc_url: ReDoc 文档路径（生产环境禁用）
        - lifespan: 应用生命周期管理器（处理启动和关闭事件）
    """
    # 创建 FastAPI 应用实例
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="企业级 FastAPI 脚手架，集成 JWT 认证和 RBAC 权限控制",
        docs_url="/docs" if settings.DEBUG else None,  # 生产环境隐藏 Swagger 文档
        redoc_url="/redoc" if settings.DEBUG else None,  # 生产环境隐藏 ReDoc 文档
        lifespan=lifespan,  # 注册生命周期管理器
    )

    # ==================== 配置 CORS 中间件 ====================
    # CORS（跨源资源共享）允许浏览器向不同源的服务器发起请求
    # 这对于前后端分离的应用架构至关重要
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,  # 允许的源列表
        allow_credentials=True,  # 允许携带凭证（cookies、认证头等）
        allow_methods=["*"],  # 允许所有 HTTP 方法
        allow_headers=["*"],  # 允许所有请求头
    )

    # ==================== 注册自定义中间件 ====================
    # 中间件按 LIFO（后进先出）顺序执行
    # 即：最后添加的中间件最先处理请求，最后处理响应
    # 
    # 请求处理顺序: RequestID → Logging → ExceptionCapture → 路由处理
    # 响应处理顺序: 路由处理 → ExceptionCapture → Logging → RequestID
    app.add_middleware(ExceptionCaptureMiddleware)  # 第三层：捕获并处理异常
    app.add_middleware(RequestLoggingMiddleware)  # 第二层：记录请求和响应日志
    app.add_middleware(RequestIDMiddleware)  # 第一层：生成唯一请求 ID

    # ==================== 注册全局异常处理器 ====================
    # 统一处理应用中抛出的各类异常，返回标准化的错误响应
    register_exception_handlers(app)

    # ==================== 注册 API 路由 ====================
    # 所有路由统一使用 /api/v1 前缀，便于 API 版本管理
    app.include_router(health.router, prefix="/api/v1")  # 健康检查路由
    app.include_router(auth.router, prefix="/api/v1")  # 认证相关路由（登录、注册、刷新令牌等）
    app.include_router(user.router, prefix="/api/v1")  # 用户管理路由
    app.include_router(role.router, prefix="/api/v1")  # 角色管理路由
    app.include_router(permission.router, prefix="/api/v1")  # 权限管理路由
    app.include_router(article.router, prefix="/api/v1")  # 文章管理路由（业务示例）

    return app