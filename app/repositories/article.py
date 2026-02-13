"""
文章仓库 - 文章模型的数据访问层。

本模块提供文章相关的数据库操作，包括：
- 关键词搜索（标题和内容）
- 按作者筛选文章
- 获取文章详情（含作者信息）

这些操作主要用于文章列表展示和搜索功能。
"""

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.article import Article, ArticleStatus
from app.repositories.base import BaseRepository

__all__ = ["ArticleRepository"]


class ArticleRepository(BaseRepository[Article]):
    """
    文章仓库类。

    继承自 BaseRepository[Article]，提供文章特有的数据访问方法。
    所有查询都使用 selectinload 预加载作者信息，优化前端展示性能。

    使用示例:
        repo = ArticleRepository(session)
        articles = await repo.filter_by_keyword("Python")
        article = await repo.get_with_author(article_id)
    """

    def __init__(self, session: AsyncSession):
        """
        初始化文章仓库。

        Args:
            session: 异步数据库会话
        """
        super().__init__(Article, session)

    async def filter_by_keyword(self, keyword: str) -> list[Article]:
        """
        按关键词搜索文章。

        在文章标题和内容中搜索包含关键词的记录。
        使用 OR 条件，匹配任一字段即返回。

        Args:
            keyword: 搜索关键词

        Returns:
            list[Article]: 匹配的文章列表（包含作者信息）
        """
        stmt = select(Article).where(
            or_(
                Article.title.contains(keyword),  # 标题包含关键词
                Article.content.contains(keyword),  # 内容包含关键词
            ),
            Article.is_deleted == False,  # noqa: E712
        ).options(selectinload(Article.author))  # 预加载作者
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def filter_by_author(self, author_id: int) -> list[Article]:
        """
        按作者 ID 筛选文章。

        获取指定用户发布的所有文章。

        Args:
            author_id: 作者用户 ID

        Returns:
            list[Article]: 该作者的所有文章列表
        """
        stmt = (
            select(Article)
            .where(
                Article.author_id == author_id,
                Article.is_deleted == False,  # noqa: E712
            )
            .options(selectinload(Article.author))
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_with_author(self, article_id: int) -> Article | None:
        """
        获取文章详情（含作者信息）。

        使用 selectinload 预加载作者信息，适用于文章详情页展示。

        Args:
            article_id: 文章 ID

        Returns:
            Article | None: 包含作者信息的文章实例
        """
        stmt = (
            select(Article)
            .where(
                Article.id == article_id,
                Article.is_deleted == False,  # noqa: E712
            )
            .options(selectinload(Article.author))
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()