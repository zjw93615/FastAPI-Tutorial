"""角色管理路由模块。

本模块提供 RBAC 角色管理相关的 API 端点，包括：
    - 创建角色（POST /roles）
    - 角色列表（GET /roles）
    - 角色详情（GET /roles/{id}）
    - 更新角色（PUT /roles/{id}）
    - 删除角色（DELETE /roles/{id}）
    - 分配权限（POST /roles/{id}/permissions）

权限要求:
    - 所有操作均需要相应的 role:* 权限
    - 内置角色（is_builtin=True）不可删除
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db
from app.dependencies.permission import require_permissions
from app.models.user import User
from app.schemas.role import RoleCreate, RoleResponse, RoleUpdate
from app.services.role import RoleService
from app.utils.response import success_response

# 创建角色管理路由器
router = APIRouter(prefix="/roles", tags=["角色管理"])


@router.post("", summary="创建角色")
async def create_role(
    request: RoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("role:create")),
):
    """
    创建新角色。

    权限要求:
        - role:create

    请求参数:
        - name: 角色名称（唯一）
        - description: 角色描述（可选）

    返回:
        - 新创建的角色信息

    异常:
        - 400: 角色名称已存在
    """
    role_service = RoleService(db)
    role = await role_service.create_role(request)
    return success_response(
        data=RoleResponse.model_validate(role).model_dump(),
        message="角色创建成功",
    )


@router.get("", summary="角色列表")
async def list_roles(
    page: int = Query(1, ge=1, description="页码，从 1 开始"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量，最大 100"),
    name: str | None = Query(None, description="角色名称（模糊匹配）"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("role:read")),
):
    """
    获取角色列表（支持分页和筛选）。

    权限要求:
        - role:read

    查询参数:
        - page: 页码
        - page_size: 每页数量
        - name: 角色名称筛选

    返回:
        - items: 角色列表（含权限信息）
        - total: 总数
        - page: 当前页码
        - page_size: 每页数量
    """
    role_service = RoleService(db)
    roles, total = await role_service.get_roles(
        page=page,
        page_size=page_size,
        keyword=name,
    )
    return success_response(
        data={
            "items": [RoleResponse.model_validate(r).model_dump() for r in roles],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.get("/{role_id}", summary="获取角色详情")
async def get_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("role:read")),
):
    """
    根据 ID 获取角色详细信息。

    权限要求:
        - role:read

    路径参数:
        - role_id: 角色 ID

    返回:
        - 角色详情（含完整权限列表）

    异常:
        - 404: 角色不存在
    """
    role_service = RoleService(db)
    role = await role_service.get_role_by_id(role_id)
    return success_response(data=RoleResponse.model_validate(role).model_dump())


@router.put("/{role_id}", summary="更新角色")
async def update_role(
    role_id: int,
    request: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("role:update")),
):
    """
    更新角色信息。

    权限要求:
        - role:update

    路径参数:
        - role_id: 角色 ID

    请求参数（均为可选）:
        - name: 新角色名称
        - description: 新描述

    返回:
        - 更新后的角色信息

    异常:
        - 404: 角色不存在
        - 400: 角色名称已被占用
    """
    role_service = RoleService(db)
    role = await role_service.update_role(role_id, request)
    return success_response(
        data=RoleResponse.model_validate(role).model_dump(),
        message="角色更新成功",
    )


@router.delete("/{role_id}", summary="删除角色")
async def delete_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("role:delete")),
):
    """
    软删除角色。

    权限要求:
        - role:delete

    路径参数:
        - role_id: 角色 ID

    限制条件:
        - 内置角色（is_builtin=True）不可删除
        - 删除角色会自动解除与用户的关联

    处理流程:
        1. 检查是否为内置角色
        2. 设置 deleted_at 时间戳
        3. 关联该角色的用户权限立即失效

    异常:
        - 404: 角色不存在
        - 400: 不能删除内置角色
    """
    role_service = RoleService(db)
    await role_service.delete_role(role_id)
    return success_response(message="角色删除成功")


@router.post("/{role_id}/permissions", summary="分配角色权限")
async def assign_permissions(
    role_id: int,
    permission_ids: list[int],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("role:assign_permission")),
):
    """
    为角色分配权限（替换原有权限）。

    权限要求:
        - role:assign_permission

    路径参数:
        - role_id: 角色 ID

    请求参数:
        - permission_ids: 权限 ID 列表（JSON 数组）

    处理流程:
        1. 清除角色原有的所有权限
        2. 分配新的权限列表
        3. 拥有该角色的用户权限立即更新

    返回:
        - 更新后的角色信息（含新权限）

    异常:
        - 404: 角色或权限不存在
    """
    role_service = RoleService(db)
    role = await role_service.assign_permissions(role_id, permission_ids)
    return success_response(
        data=RoleResponse.model_validate(role).model_dump(),
        message="权限分配成功",
    )