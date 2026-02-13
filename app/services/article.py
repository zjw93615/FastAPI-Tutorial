"""
文章服务 - 文章管理业务逻辑。

本模块处理文章的 CRUD 操作和权限验证，包括：
- 文章的增删改查
- 基于作者的权限控制
- 文章列表的筛选和分页

权限设计：
    - 任何已登录用户可以创建文章
    - 只有文章作者或超级管理员可以编辑/删除文章
    - 文章删除采用软删除方式
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.article import Article
from app.models.user import User
from app.repositories.article import ArticleRepository
from app.schemas.article import ArticleCreate, ArticleListQuery, ArticleUpdate
from app.utils.error_codes import ErrorCode
from app.utils.exceptions import AuthorizationException, NotFoundException

__all__ = ["ArticleService"]


class ArticleService:
    """
    文章服务类。

    处理文章的业务逻辑，包括作者权限验证。
    超级管理员（super_admin）可以绕过作者检查。

    Attributes:
        session: 数据库会话
        article_repo: 文章仓库

    使用示例:
        service = ArticleService(session)
        article = await service.create_article(create_request, author_id)
        await service.delete_article(article_id, current_user)
    """

    def __init__(self, session: AsyncSession):
        """
        初始化文章服务。

        Args:
            session: 异步数据库会话
        """
        self.session = session
        self.article_repo = ArticleRepository(session)

    async def get_article(self, article_id: int) -> Article:
        """
        获取文章详情。

        返回文章信息及其作者信息。

        Args:
            article_id: 文章 ID

        Returns:
            Article: 包含作者信息的文章实例

        Raises:
            NotFoundException: 文章不存在
        """
        article = await self.article_repo.get_with_author(article_id)
        if not article:
            raise NotFoundException(
                message="文章不存在",
                code=ErrorCode.ARTICLE_NOT_FOUND,
            )
        return article

    async def list_articles(
        self,
        page: int,
        page_size: int,
        query: ArticleListQuery,
    ) -> tuple[list[Article], int]:
        """
        获取文章列表（带筛选和分页）。

        支持按状态、作者、关键词筛选文章。

        Args:
            page: 页码
            page_size: 每页数量
            query: 查询条件（状态、作者ID、关键词）

        Returns:
            tuple[list[Article], int]: 文章列表和总数
        """
        filters = []

        # 按状态筛选
        if query.status:
            filters.append(Article.status == query.status)
        # 按作者筛选
        if query.author_id:
            filters.append(Article.author_id == query.author_id)
        # 关键词搜索（标题或内容）
        if query.keyword:
            from sqlalchemy import or_
            filters.append(
                or_(
                    Article.title.contains(query.keyword),
                    Article.content.contains(query.keyword),
                )
            )

        return await self.article_repo.get_list(
            page=page,
            page_size=page_size,
            filters=filters,
        )

    async def create_article(self, request: ArticleCreate, author_id: int) -> Article:
        """
        创建新文章。

        Args:
            request: 文章创建请求数据
            author_id: 作者用户 ID

        Returns:
            Article: 创建的文章（包含作者信息）
        """
        article = await self.article_repo.create(
            **request.model_dump(),
            author_id=author_id,
        )
        await self.session.commit()
        return await self.article_repo.get_with_author(article.id)

    async def update_article(
        self,
        article_id: int,
        request: ArticleUpdate,
        current_user: User,
    ) -> Article:
        """
        更新文章（带作者权限检查）。

        只有文章作者或超级管理员可以编辑文章。

        Args:
            article_id: 文章 ID
            request: 更新请求数据
            current_user: 当前操作用户（需要预加载角色）

        Returns:
            Article: 更新后的文章

        Raises:
            NotFoundException: 文章不存在
            AuthorizationException: 无权编辑此文章
        """
        article = await self.article_repo.get_by_id(article_id)
        if not article:
            raise NotFoundException(
                message="文章不存在",
                code=ErrorCode.ARTICLE_NOT_FOUND,
            )

        # 检查是否是超级管理员
        is_super_admin = any(role.name == "super_admin" for role in current_user.roles)

        # 非超级管理员必须是作者本人
        if not is_super_admin and article.author_id != current_user.id:
            raise AuthorizationException(
                message="只能编辑自己的文章",
                code=ErrorCode.ARTICLE_ACCESS_DENIED,
            )

        update_data = request.model_dump(exclude_unset=True)
        updated_article = await self.article_repo.update(article, **update_data)
        await self.session.commit()
        return await self.article_repo.get_with_author(updated_article.id)

    async def delete_article(self, article_id: int, current_user: User) -> None:
        """
        删除文章（带作者权限检查）。

        只有文章作者或超级管理员可以删除文章。
        删除采用软删除方式。

        Args:
            article_id: 文章 ID
            current_user: 当前操作用户（需要预加载角色）

        Raises:
            NotFoundException: 文章不存在
            AuthorizationException: 无权删除此文章
        """
        article = await self.article_repo.get_by_id(article_id)
        if not article:
            raise NotFoundException(
                message="文章不存在",
                code=ErrorCode.ARTICLE_NOT_FOUND,
            )

        # 检查是否是超级管理员
        is_super_admin = any(role.name == "super_admin" for role in current_user.roles)

        # 非超级管理员必须是作者本人
        if not is_super_admin and article.author_id != current_user.id:
            raise AuthorizationException(
                message="只能删除自己的文章",
                code=ErrorCode.ARTICLE_ACCESS_DENIED,
            )

        await self.article_repo.soft_delete(article)
        await self.session.commit()
