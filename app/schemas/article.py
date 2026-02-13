"""
文章相关模式定义模块。

本模块定义了文章管理相关的请求和响应模式。

主要模式:
    - ArticleCreate: 创建文章请求
    - ArticleUpdate: 更新文章请求
    - ArticleResponse: 文章响应（含作者信息）
    - ArticleListQuery: 文章列表查询参数
    - ArticleAuthorInfo: 作者简要信息

文章状态:
    - DRAFT: 草稿（仅作者可见）
    - PUBLISHED: 已发布（公开可见）
    - ARCHIVED: 已归档（仅作者可见）
"""

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.article import ArticleStatus

__all__ = [
    "ArticleCreate",
    "ArticleUpdate",
    "ArticleResponse",
    "ArticleListQuery",
    "ArticleAuthorInfo",
]


class ArticleAuthorInfo(BaseModel):
    """
    文章作者简要信息模式。

    仅包含作者的基本展示信息。

    属性:
        id: 作者用户 ID
        username: 作者用户名
        avatar: 作者头像 URL（可选）
    """

    id: int
    username: str
    avatar: str | None = None

    model_config = {"from_attributes": True}


class ArticleCreate(BaseModel):
    """
    创建文章请求模式。

    属性:
        title: 文章标题（1-200 字符）
        content: 文章内容（必填）
        summary: 文章摘要（可选，最大 500 字符）
        status: 发布状态（默认草稿）
    """

    title: str = Field(..., min_length=1, max_length=200, description="文章标题")
    content: str = Field(..., min_length=1, description="文章内容")
    summary: str | None = Field(None, max_length=500, description="文章摘要")
    status: ArticleStatus = Field(default=ArticleStatus.DRAFT, description="发布状态")


class ArticleUpdate(BaseModel):
    """
    更新文章请求模式。

    支持部分更新，只需提供要修改的字段。

    属性:
        title: 文章标题（可选）
        content: 文章内容（可选）
        summary: 文章摘要（可选）
        status: 发布状态（可选）
    """

    title: str | None = Field(None, min_length=1, max_length=200, description="文章标题")
    content: str | None = Field(None, min_length=1, description="文章内容")
    summary: str | None = Field(None, max_length=500, description="文章摘要")
    status: ArticleStatus | None = Field(None, description="发布状态")


class ArticleResponse(BaseModel):
    """
    文章响应模式。

    包含文章完整信息和作者信息。

    属性:
        id: 文章 ID
        title: 文章标题
        content: 文章内容
        summary: 文章摘要
        status: 发布状态
        author: 作者信息（嵌套对象）
        created_at: 创建时间
        updated_at: 更新时间
    """

    id: int = Field(..., description="文章 ID")
    title: str = Field(..., description="文章标题")
    content: str = Field(..., description="文章内容")
    summary: str | None = Field(None, description="文章摘要")
    status: ArticleStatus = Field(..., description="发布状态")
    author: ArticleAuthorInfo = Field(..., description="作者信息")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    model_config = {"from_attributes": True}


class ArticleListQuery(BaseModel):
    """
    文章列表查询参数模式。

    用于筛选和搜索文章列表。

    属性:
        keyword: 搜索关键词（匹配标题和内容）
        author_id: 按作者 ID 筛选
        status: 按发布状态筛选
    """

    keyword: str | None = Field(None, description="搜索关键词（标题/内容）")
    author_id: int | None = Field(None, ge=1, description="作者 ID")
    status: ArticleStatus | None = Field(None, description="发布状态")
