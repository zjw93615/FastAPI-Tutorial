"""
文章管理路由模块。

本模块提供文章内容管理相关的 API 端点，包括：
    - 创建文章（POST /articles）
    - 文章列表（GET /articles）
    - 文章详情（GET /articles/{id}）
    - 更新文章（PUT /articles/{id}）
    - 删除文章（DELETE /articles/{id}）

权限控制:
    - 创建文章需要 article:create 权限
    - 查看文章需要登录认证
    - 更新/删除需要相应权限，且仅作者或超级管理员可操作
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.dependencies.permission import require_permissions
from app.models.user import User
from app.schemas.article import ArticleCreate, ArticleListQuery, ArticleResponse, ArticleUpdate
from app.services.article import ArticleService
from app.utils.response import success_response

# 创建文章管理路由器
router = APIRouter(prefix="/articles", tags=["文章管理"])


@router.post("", summary="创建文章")
async def create_article(
    request: ArticleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("article:create")),
):
    """
    创建新文章。

    权限要求:
        - article:create

    请求参数:
        - title: 文章标题
        - content: 文章内容
        - status: 文章状态（draft/published，可选）

    处理流程:
        1. 验证用户权限
        2. 创建文章，自动设置当前用户为作者
        3. 返回创建的文章信息

    返回:
        - 新创建的文章详情（含作者信息）
    """
    article_service = ArticleService(db)
    # 自动将当前用户设置为文章作者
    article = await article_service.create_article(request, current_user.id)
    return success_response(
        data=ArticleResponse.model_validate(article).model_dump(),
        message="文章创建成功",
    )


@router.get("", summary="文章列表")
async def list_articles(
    page: int = Query(1, ge=1, description="页码，从 1 开始"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量，最大 100"),
    title: str | None = Query(None, description="标题（模糊匹配）"),
    author_id: int | None = Query(None, description="作者 ID"),
    status: str | None = Query(None, description="文章状态（draft/published）"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    获取文章列表（支持分页和筛选）。

    权限要求:
        - 仅需登录认证

    查询参数:
        - page: 页码
        - page_size: 每页数量
        - title: 标题筛选（模糊匹配）
        - author_id: 作者筛选
        - status: 状态筛选

    返回:
        - items: 文章列表
        - total: 总数
        - page: 当前页码
        - page_size: 每页数量
    """
    article_service = ArticleService(db)
    query = ArticleListQuery(
        keyword=title,
        author_id=author_id,
        status=status,
    )
    articles, total = await article_service.get_articles(query)
    return success_response(
        data={
            "items": [ArticleResponse.model_validate(a).model_dump() for a in articles],
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )


@router.get("/{article_id}", summary="获取文章详情")
async def get_article(
    article_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    根据 ID 获取文章详细信息。

    权限要求:
        - 仅需登录认证

    路径参数:
        - article_id: 文章 ID

    返回:
        - 文章详情（含作者信息）

    异常:
        - 404: 文章不存在
    """
    article_service = ArticleService(db)
    article = await article_service.get_article_by_id(article_id)
    return success_response(data=ArticleResponse.model_validate(article).model_dump())


@router.put("/{article_id}", summary="更新文章")
async def update_article(
    article_id: int,
    request: ArticleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("article:update")),
):
    """
    更新文章内容。

    权限要求:
        - article:update
        - 仅作者本人或超级管理员可操作

    路径参数:
        - article_id: 文章 ID

    请求参数（均为可选）:
        - title: 新标题
        - content: 新内容
        - status: 新状态

    授权逻辑:
        1. 检查用户是否有 article:update 权限
        2. 检查用户是否为文章作者或超级管理员
        3. 非作者且非超管时抛出 403 异常

    异常:
        - 404: 文章不存在
        - 403: 无权修改他人文章
    """
    article_service = ArticleService(db)
    # 服务层会验证是否为作者或超级管理员
    article = await article_service.update_article(article_id, request, current_user)
    return success_response(
        data=ArticleResponse.model_validate(article).model_dump(),
        message="文章更新成功",
    )


@router.delete("/{article_id}", summary="删除文章")
async def delete_article(
    article_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_permissions("article:delete")),
):
    """
    软删除文章。

    权限要求:
        - article:delete
        - 仅作者本人或超级管理员可操作

    路径参数:
        - article_id: 文章 ID

    处理流程:
        1. 验证权限
        2. 设置 deleted_at 时间戳（软删除）
        3. 文章数据保留但不再显示

    异常:
        - 404: 文章不存在
        - 403: 无权删除他人文章
    """
    article_service = ArticleService(db)
    # 服务层会验证是否为作者或超级管理员
    await article_service.delete_article(article_id, current_user)
    return success_response(message="文章删除成功")
