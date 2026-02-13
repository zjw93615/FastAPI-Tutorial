"""
用户管理路由模块。

本模块提供用户管理相关的 API 端点，包括：
    - 创建用户（POST /users）
    - 用户列表（GET /users）
    - 用户详情（GET /users/{id}）
    - 更新用户（PUT /users/{id}）
    - 删除用户（DELETE /users/{id}）
    - 分配角色（POST /users/{id}/roles）
    - 当前用户信息（GET /users/me）

权限要求:
    - 用户管理操作需要相应的 user:* 权限
    - 获取当前用户信息仅需登录认证
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.dependencies.permission import require_permissions
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.user import UserService
from app.utils.response import success_response

# 创建用户管理路由器
router = APIRouter(prefix="/users", tags=["用户管理"])


@router.post("", summary="创建用户")
async def create_user(
    request: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("user:create")),
):
    """
    创建新用户（管理员操作）。

    权限要求:
        - user:create

    请求参数:
        - username: 用户名（唯一）
        - email: 邮箱地址（唯一）
        - password: 初始密码
        - is_active: 是否激活（可选，默认 True）

    返回:
        - 新创建的用户信息
    """
    user_service = UserService(db)
    user = await user_service.create_user(request)
    return success_response(
        data=UserResponse.model_validate(user).model_dump(),
        message="用户创建成功",
    )


@router.get("", summary="用户列表")
async def list_users(
    page: int = Query(1, ge=1, description="页码，从 1 开始"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量，最大 100"),
    username: str | None = Query(None, description="用户名（模糊匹配）"),
    email: str | None = Query(None, description="邮箱（模糊匹配）"),
    is_active: bool | None = Query(None, description="激活状态筛选"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("user:read")),
):
    """
    获取用户列表（支持分页和筛选）。

    权限要求:
        - user:read

    查询参数:
        - page: 页码
        - page_size: 每页数量
        - username: 用户名筛选
        - email: 邮箱筛选
        - is_active: 激活状态筛选

    返回:
        - items: 用户列表
        - total: 总数
        - page: 当前页码
        - page_size: 每页数量
    """
    user_service = UserService(db)
    users, total = await user_service.get_users(
        page=page,
        page_size=page_size,
        username=username,
        email=email,
        is_active=is_active,
    )
    return success_response(
        data={
            "items": [UserResponse.model_validate(u).model_dump() for u in users],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.get("/me", summary="获取当前用户信息")
async def get_profile(
    current_user: User = Depends(get_current_user),
):
    """
    获取当前登录用户的个人信息。

    权限要求:
        - 仅需有效的登录认证

    返回:
        - 当前用户的完整信息（含角色和权限）
    """
    return success_response(data=UserResponse.model_validate(current_user).model_dump())


@router.get("/{user_id}", summary="获取用户详情")
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("user:read")),
):
    """
    根据 ID 获取用户详细信息。

    权限要求:
        - user:read

    路径参数:
        - user_id: 用户 ID

    返回:
        - 用户详细信息

    异常:
        - 404: 用户不存在
    """
    user_service = UserService(db)
    user = await user_service.get_user_by_id(user_id)
    return success_response(data=UserResponse.model_validate(user).model_dump())


@router.put("/{user_id}", summary="更新用户信息")
async def update_user(
    user_id: int,
    request: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("user:update")),
):
    """
    更新用户信息。

    权限要求:
        - user:update

    路径参数:
        - user_id: 用户 ID

    请求参数（均为可选）:
        - username: 新用户名
        - email: 新邮箱
        - is_active: 激活状态

    返回:
        - 更新后的用户信息

    异常:
        - 404: 用户不存在
        - 400: 用户名或邮箱已被占用
    """
    user_service = UserService(db)
    user = await user_service.update_user(user_id, request)
    return success_response(
        data=UserResponse.model_validate(user).model_dump(),
        message="用户更新成功",
    )


@router.delete("/{user_id}", summary="删除用户")
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("user:delete")),
):
    """
    软删除用户（标记为已删除，数据保留）。

    权限要求:
        - user:delete

    路径参数:
        - user_id: 用户 ID

    处理流程:
        1. 检查用户是否存在
        2. 设置 deleted_at 时间戳
        3. 用户数据保留但无法登录

    异常:
        - 404: 用户不存在
    """
    user_service = UserService(db)
    await user_service.delete_user(user_id)
    return success_response(message="用户删除成功")


@router.post("/{user_id}/roles", summary="分配用户角色")
async def assign_roles(
    user_id: int,
    role_ids: list[int],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("user:assign_role")),
):
    """
    为用户分配角色（替换原有角色）。

    权限要求:
        - user:assign_role

    路径参数:
        - user_id: 用户 ID

    请求参数:
        - role_ids: 角色 ID 列表（JSON 数组）

    处理流程:
        1. 清除用户原有的所有角色
        2. 分配新的角色列表
        3. 用户权限立即生效

    返回:
        - 更新后的用户信息（含新角色）

    异常:
        - 404: 用户或角色不存在
    """
    user_service = UserService(db)
    user = await user_service.assign_roles(user_id, role_ids)
    return success_response(
        data=UserResponse.model_validate(user).model_dump(),
        message="角色分配成功",
    )