"""
文章仓库单元测试。

测试内容：
- filter_by_keyword: 关键词搜索
- filter_by_author: 按作者筛选
- get_with_author: 获取文章详情（含作者）

注意：这些是纯单元测试，使用 Mock 验证方法调用逻辑。
"""

from unittest.mock import AsyncMock, MagicMock
import pytest

from app.repositories.article import ArticleRepository
from app.models.article import Article


class TestArticleRepositoryFilterByKeyword:
    """filter_by_keyword 方法测试。"""

    async def test_filter_by_keyword_found(self, mock_session, sample_article):
        """测试找到匹配文章时返回列表。"""
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [sample_article]
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        
        repo = ArticleRepository(mock_session)
        result = await repo.filter_by_keyword("测试")
        
        assert len(result) == 1
        assert result[0] == sample_article
        mock_session.execute.assert_called_once()

    async def test_filter_by_keyword_not_found(self, mock_session):
        """测试未找到匹配文章时返回空列表。"""
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        
        repo = ArticleRepository(mock_session)
        result = await repo.filter_by_keyword("不存在的关键词")
        
        assert result == []


class TestArticleRepositoryFilterByAuthor:
    """filter_by_author 方法测试。"""

    async def test_filter_by_author_found(self, mock_session, sample_article):
        """测试找到作者的文章时返回列表。"""
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [sample_article]
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        
        repo = ArticleRepository(mock_session)
        result = await repo.filter_by_author(1)
        
        assert len(result) == 1
        assert result[0] == sample_article

    async def test_filter_by_author_not_found(self, mock_session):
        """测试作者无文章时返回空列表。"""
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        
        repo = ArticleRepository(mock_session)
        result = await repo.filter_by_author(999)
        
        assert result == []


class TestArticleRepositoryGetWithAuthor:
    """get_with_author 方法测试。"""

    async def test_get_with_author_found(self, mock_session, sample_article):
        """测试找到文章时返回带作者的文章。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_article
        mock_session.execute.return_value = mock_result
        
        repo = ArticleRepository(mock_session)
        result = await repo.get_with_author(1)
        
        assert result == sample_article

    async def test_get_with_author_not_found(self, mock_session):
        """测试未找到文章时返回 None。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        repo = ArticleRepository(mock_session)
        result = await repo.get_with_author(999)
        
        assert result is None


class TestArticleRepositoryInit:
    """仓库初始化测试。"""

    def test_repository_initializes_with_session(self, mock_session):
        """测试仓库正确初始化。"""
        repo = ArticleRepository(mock_session)
        
        assert repo.session == mock_session
        assert repo.model == Article
