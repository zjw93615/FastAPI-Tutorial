"""
用户仓库单元测试。

测试内容：
- get_by_username: 按用户名查询
- get_by_email: 按邮箱查询  
- get_with_roles_and_permissions: 预加载角色权限

注意：这些是纯单元测试，使用 Mock 验证方法调用逻辑。
"""

from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from app.repositories.user import UserRepository
from app.models.user import User


class TestUserRepositoryGetByUsername:
    """get_by_username 方法测试。"""

    async def test_get_by_username_found(self, mock_session, sample_user):
        """测试找到用户时返回用户对象。"""
        # 配置 mock 返回用户
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_user
        mock_session.execute.return_value = mock_result
        
        repo = UserRepository(mock_session)
        result = await repo.get_by_username("testuser")
        
        assert result == sample_user
        mock_session.execute.assert_called_once()

    async def test_get_by_username_not_found(self, mock_session):
        """测试未找到用户时返回 None。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        repo = UserRepository(mock_session)
        result = await repo.get_by_username("nonexistent")
        
        assert result is None


class TestUserRepositoryGetByEmail:
    """get_by_email 方法测试。"""

    async def test_get_by_email_found(self, mock_session, sample_user):
        """测试找到用户时返回用户对象。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_user
        mock_session.execute.return_value = mock_result
        
        repo = UserRepository(mock_session)
        result = await repo.get_by_email("test@example.com")
        
        assert result == sample_user

    async def test_get_by_email_not_found(self, mock_session):
        """测试未找到用户时返回 None。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        repo = UserRepository(mock_session)
        result = await repo.get_by_email("notfound@example.com")
        
        assert result is None


class TestUserRepositoryGetWithRolesAndPermissions:
    """get_with_roles_and_permissions 方法测试。"""

    async def test_get_with_roles_and_permissions_found(self, mock_session, sample_user):
        """测试找到用户时返回带角色权限的用户。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_user
        mock_session.execute.return_value = mock_result
        
        repo = UserRepository(mock_session)
        result = await repo.get_with_roles_and_permissions(1)
        
        assert result == sample_user
        mock_session.execute.assert_called_once()

    async def test_get_with_roles_and_permissions_not_found(self, mock_session):
        """测试未找到用户时返回 None。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        repo = UserRepository(mock_session)
        result = await repo.get_with_roles_and_permissions(999)
        
        assert result is None


class TestUserRepositoryInit:
    """仓库初始化测试。"""

    def test_repository_initializes_with_session(self, mock_session):
        """测试仓库正确初始化。"""
        repo = UserRepository(mock_session)
        
        assert repo.session == mock_session
        assert repo.model == User
