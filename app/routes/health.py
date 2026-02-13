"""
健康检查路由模块。

本模块提供系统健康状态检查的 API 端点，用于：
    - 负载均衡器健康探测
    - 容器编排平台存活/就绪探针
    - 运维监控和告警

端点列表:
    - GET /health: 基础健康检查（无依赖检查）
    - GET /health/db: 数据库连接检查
    - GET /health/redis: Redis 连接检查
    - GET /health/all: 完整系统检查

访问权限:
    - 所有端点均为公开访问，无需认证
"""

from fastapi import APIRouter, Depends
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db
from app.dependencies.redis import get_redis
from app.utils.response import success_response

# 创建健康检查路由器
router = APIRouter(prefix="/health", tags=["健康检查"])


@router.get("", summary="基础健康检查")
async def health_check():
    """
    基础健康检查端点。

    访问权限:
        - 公开访问

    说明:
        - 仅检查应用是否正常运行
        - 不检查外部依赖（数据库、Redis）
        - 响应速度最快，适合高频探测

    返回:
        - status: "healthy"
    """
    return success_response(data={"status": "healthy"})


@router.get("/db", summary="数据库健康检查")
async def db_health_check(db: AsyncSession = Depends(get_db)):
    """
    数据库连接健康检查。

    访问权限:
        - 公开访问

    检查内容:
        - 执行 SELECT 1 查询验证数据库连接
        - 检测连接池状态和数据库可用性

    返回:
        - database: "healthy" 或 "unhealthy"
        - error: 错误信息（仅在异常时返回）
    """
    try:
        # 执行简单查询验证数据库连接
        result = await db.execute(text("SELECT 1"))
        result.scalar()
        return success_response(data={"database": "healthy"})
    except Exception as e:
        return success_response(
            data={"database": "unhealthy", "error": str(e)},
            code=500,
        )


@router.get("/redis", summary="Redis 健康检查")
async def redis_health_check(redis: Redis = Depends(get_redis)):
    """
    Redis 连接健康检查。

    访问权限:
        - 公开访问

    检查内容:
        - 执行 PING 命令验证 Redis 连接
        - 检测 Redis 服务可用性

    返回:
        - redis: "healthy" 或 "unhealthy"
        - error: 错误信息（仅在异常时返回）
    """
    try:
        # 执行 PING 命令验证 Redis 连接
        await redis.ping()
        return success_response(data={"redis": "healthy"})
    except Exception as e:
        return success_response(
            data={"redis": "unhealthy", "error": str(e)},
            code=500,
        )


@router.get("/all", summary="完整系统健康检查")
async def full_health_check(
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    """
    完整系统健康检查。

    访问权限:
        - 公开访问

    检查内容:
        - 数据库连接状态
        - Redis 连接状态
        - 汇总整体健康状态

    返回:
        - overall: "healthy"（全部正常）或 "degraded"（部分异常）
        - database: 数据库状态
        - redis: Redis 状态
        - *_error: 各组件的错误信息（仅在异常时返回）

    状态码:
        - 200: 所有组件正常
        - 500: 存在异常组件
    """
    status = {"overall": "healthy"}

    # 检查数据库连接
    try:
        result = await db.execute(text("SELECT 1"))
        result.scalar()
        status["database"] = "healthy"
    except Exception as e:
        status["database"] = "unhealthy"
        status["database_error"] = str(e)
        status["overall"] = "degraded"

    # 检查 Redis 连接
    try:
        await redis.ping()
        status["redis"] = "healthy"
    except Exception as e:
        status["redis"] = "unhealthy"
        status["redis_error"] = str(e)
        status["overall"] = "degraded"

    return success_response(
        data=status,
        code=200 if status["overall"] == "healthy" else 500,
    )