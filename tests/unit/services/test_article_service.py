"""
文章服务单元测试。

测试内容：
- get_article: 获取文章详情
- list_articles: 获取文章列表
- create_article: 创建文章
- update_article: 更新文章（含权限检查）
- delete_article: 删除文章（含权限检查）

注意：这些是纯单元测试，使用 Mock 验证业务逻辑。
"""

from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from app.services.article import ArticleService
from app.schemas.article import ArticleCreate, ArticleListQuery, ArticleUpdate
from app.utils.exceptions import AuthorizationException, NotFoundException


class TestArticleServiceGetArticle:
    """get_article 方法测试。"""

    async def test_get_article_success(self, mock_session, sample_article):
        """测试成功获取文章。"""
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_with_author.return_value = sample_article
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            result = await service.get_article(1)
            
            assert result == sample_article
            mock_repo.get_with_author.assert_called_once_with(1)

    async def test_get_article_not_found(self, mock_session):
        """测试文章不存在时抛出异常。"""
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_with_author.return_value = None
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.get_article(999)
            
            assert "文章不存在" in str(exc_info.value.message)


class TestArticleServiceListArticles:
    """list_articles 方法测试。"""

    async def test_list_articles_success(self, mock_session, sample_article):
        """测试成功获取文章列表。"""
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_list.return_value = ([sample_article], 1)
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            query = ArticleListQuery()
            articles, total = await service.list_articles(page=1, page_size=10, query=query)
            
            assert len(articles) == 1
            assert total == 1

    async def test_list_articles_with_filters(self, mock_session, sample_article):
        """测试带筛选条件的文章列表。"""
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_list.return_value = ([sample_article], 1)
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            query = ArticleListQuery(status="published", author_id=1, keyword="测试")
            articles, total = await service.list_articles(page=1, page_size=10, query=query)
            
            mock_repo.get_list.assert_called_once()
            # 验证filters参数存在
            call_args = mock_repo.get_list.call_args
            assert "filters" in call_args.kwargs

    async def test_list_articles_empty(self, mock_session):
        """测试空文章列表。"""
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_list.return_value = ([], 0)
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            query = ArticleListQuery()
            articles, total = await service.list_articles(page=1, page_size=10, query=query)
            
            assert articles == []
            assert total == 0


class TestArticleServiceCreateArticle:
    """create_article 方法测试。"""

    async def test_create_article_success(self, mock_session, sample_article):
        """测试成功创建文章。"""
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.create.return_value = sample_article
            mock_repo.get_with_author.return_value = sample_article
            MockArticleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            request = ArticleCreate(
                title="测试文章",
                content="测试内容",
                status="draft"
            )
            result = await service.create_article(request, author_id=1)
            
            assert result == sample_article
            mock_repo.create.assert_called_once()
            mock_session.commit.assert_called_once()


class TestArticleServiceUpdateArticle:
    """update_article 方法测试。"""

    async def test_update_article_by_author(self, mock_session, sample_article, sample_user):
        """测试作者更新自己的文章。"""
        sample_article.author_id = sample_user.id
        sample_user.roles = []  # 非管理员
        
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_article
            mock_repo.update.return_value = sample_article
            mock_repo.get_with_author.return_value = sample_article
            MockArticleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            request = ArticleUpdate(title="更新后的标题")
            result = await service.update_article(1, request, sample_user)
            
            assert result == sample_article
            mock_repo.update.assert_called_once()

    async def test_update_article_by_super_admin(self, mock_session, sample_article, sample_user, sample_role):
        """测试超级管理员更新任意文章。"""
        sample_article.author_id = 999  # 不是当前用户的文章
        sample_role.name = "super_admin"
        sample_user.roles = [sample_role]
        
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_article
            mock_repo.update.return_value = sample_article
            mock_repo.get_with_author.return_value = sample_article
            MockArticleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            request = ArticleUpdate(title="管理员更新")
            result = await service.update_article(1, request, sample_user)
            
            assert result == sample_article

    async def test_update_article_not_found(self, mock_session, sample_user):
        """测试文章不存在时抛出异常。"""
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            request = ArticleUpdate(title="更新")
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.update_article(999, request, sample_user)
            
            assert "文章不存在" in str(exc_info.value.message)

    async def test_update_article_not_author(self, mock_session, sample_article, sample_user):
        """测试非作者更新他人文章时抛出异常。"""
        sample_article.author_id = 999  # 不是当前用户的文章
        sample_user.roles = []  # 非管理员
        
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_article
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            request = ArticleUpdate(title="试图更新")
            
            with pytest.raises(AuthorizationException) as exc_info:
                await service.update_article(1, request, sample_user)
            
            assert "只能编辑自己的文章" in str(exc_info.value.message)


class TestArticleServiceDeleteArticle:
    """delete_article 方法测试。"""

    async def test_delete_article_by_author(self, mock_session, sample_article, sample_user):
        """测试作者删除自己的文章。"""
        sample_article.author_id = sample_user.id
        sample_user.roles = []
        
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_article
            mock_repo.soft_delete.return_value = None
            MockArticleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            await service.delete_article(1, sample_user)
            
            mock_repo.soft_delete.assert_called_once_with(sample_article)
            mock_session.commit.assert_called_once()

    async def test_delete_article_by_super_admin(self, mock_session, sample_article, sample_user, sample_role):
        """测试超级管理员删除任意文章。"""
        sample_article.author_id = 999
        sample_role.name = "super_admin"
        sample_user.roles = [sample_role]
        
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_article
            mock_repo.soft_delete.return_value = None
            MockArticleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            await service.delete_article(1, sample_user)
            
            mock_repo.soft_delete.assert_called_once()

    async def test_delete_article_not_found(self, mock_session, sample_user):
        """测试文章不存在时抛出异常。"""
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.delete_article(999, sample_user)
            
            assert "文章不存在" in str(exc_info.value.message)

    async def test_delete_article_not_author(self, mock_session, sample_article, sample_user):
        """测试非作者删除他人文章时抛出异常。"""
        sample_article.author_id = 999
        sample_user.roles = []
        
        with patch("app.services.article.ArticleRepository") as MockArticleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_article
            MockArticleRepo.return_value = mock_repo
            
            service = ArticleService(mock_session)
            service.article_repo = mock_repo
            
            with pytest.raises(AuthorizationException) as exc_info:
                await service.delete_article(1, sample_user)
            
            assert "只能删除自己的文章" in str(exc_info.value.message)


class TestArticleServiceInit:
    """服务初始化测试。"""

    def test_service_initializes_correctly(self, mock_session):
        """测试服务正确初始化。"""
        service = ArticleService(mock_session)
        
        assert service.session == mock_session
        assert service.article_repo is not None
