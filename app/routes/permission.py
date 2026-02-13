"""
权限管理路由模块。

本模块提供 RBAC 权限定义管理相关的 API 端点，包括：
    - 创建权限（POST /permissions）
    - 权限列表（GET /permissions）
    - 权限详情（GET /permissions/{id}）
    - 更新权限（PUT /permissions/{id}）
    - 删除权限（DELETE /permissions/{id}）

权限命名规范:
    - 格式: resource:action（如 user:create, article:read）
    - resource: 资源类型（user, role, permission, article 等）
    - action: 操作类型（create, read, update, delete 等）

权限要求:
    - 所有操作均需要相应的 permission:* 权限
    - 通常只有超级管理员才能管理权限定义
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db
from app.dependencies.permission import require_permissions
from app.models.user import User
from app.schemas.permission import (
    PermissionCreate,
    PermissionUpdate,
    PermissionResponse,
)
from app.services.permission import PermissionService
from app.utils.response import success_response

# 创建权限管理路由器
router = APIRouter(prefix="/permissions", tags=["权限管理"])


@router.post("", summary="创建权限")
async def create_permission(
    request: PermissionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("permission:create")),
):
    """
    创建新的权限定义。

    权限要求:
        - permission:create

    请求参数:
        - name: 权限名称（唯一，格式: resource:action）
        - resource: 资源类型
        - action: 操作类型
        - description: 权限描述（可选）

    返回:
        - 新创建的权限信息

    异常:
        - 400: 权限名称已存在
    """
    permission_service = PermissionService(db)
    permission = await permission_service.create_permission(request)
    return success_response(
        data=PermissionResponse.model_validate(permission).model_dump(),
        message="权限创建成功",
    )


@router.get("", summary="权限列表")
async def list_permissions(
    page: int = Query(1, ge=1, description="页码，从 1 开始"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量，最大 100"),
    resource: str | None = Query(None, description="资源类型筛选"),
    action: str | None = Query(None, description="操作类型筛选"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("permission:read")),
):
    """
    获取权限列表（支持分页和筛选）。

    权限要求:
        - permission:read

    查询参数:
        - page: 页码
        - page_size: 每页数量
        - resource: 资源类型筛选（如 user, article）
        - action: 操作类型筛选（如 create, read）

    返回:
        - items: 权限列表
        - total: 总数
        - page: 当前页码
        - page_size: 每页数量
    """
    permission_service = PermissionService(db)
    permissions, total = await permission_service.get_permissions(
        page=page,
        page_size=page_size,
        keyword=resource,  # 使用 resource 作为搜索关键字
    )
    return success_response(
        data={
            "items": [PermissionResponse.model_validate(p).model_dump() for p in permissions],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.get("/{permission_id}", summary="获取权限详情")
async def get_permission(
    permission_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("permission:read")),
):
    """
    根据 ID 获取权限详细信息。

    权限要求:
        - permission:read

    路径参数:
        - permission_id: 权限 ID

    返回:
        - 权限详情

    异常:
        - 404: 权限不存在
    """
    permission_service = PermissionService(db)
    permission = await permission_service.get_permission_by_id(permission_id)
    return success_response(data=PermissionResponse.model_validate(permission).model_dump())


@router.put("/{permission_id}", summary="更新权限")
async def update_permission(
    permission_id: int,
    request: PermissionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("permission:update")),
):
    """
    更新权限信息。

    权限要求:
        - permission:update

    路径参数:
        - permission_id: 权限 ID

    请求参数（均为可选）:
        - name: 新权限名称
        - resource: 新资源类型
        - action: 新操作类型
        - description: 新描述

    注意:
        - 修改权限名称会影响所有使用该权限的角色
        - 建议谨慎修改已分配的权限

    返回:
        - 更新后的权限信息

    异常:
        - 404: 权限不存在
        - 400: 权限名称已被占用
    """
    permission_service = PermissionService(db)
    permission = await permission_service.update_permission(permission_id, request)
    return success_response(
        data=PermissionResponse.model_validate(permission).model_dump(),
        message="权限更新成功",
    )


@router.delete("/{permission_id}", summary="删除权限")
async def delete_permission(
    permission_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("permission:delete")),
):
    """
    软删除权限。

    权限要求:
        - permission:delete

    路径参数:
        - permission_id: 权限 ID

    处理流程:
        1. 检查权限是否存在
        2. 设置 deleted_at 时间戳
        3. 权限从所有角色中自动移除

    注意:
        - 删除权限会影响所有拥有该权限的角色
        - 建议先检查权限的使用情况

    异常:
        - 404: 权限不存在
    """
    permission_service = PermissionService(db)
    await permission_service.delete_permission(permission_id)
    return success_response(message="权限删除成功")