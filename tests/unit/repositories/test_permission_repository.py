"""
权限仓库单元测试。

测试内容：
- get_by_code: 按代码查找权限
- filter_by_resource: 按资源类型筛选权限

注意：这些是纯单元测试，使用 Mock 验证方法调用逻辑。
"""

from unittest.mock import AsyncMock, MagicMock
import pytest

from app.repositories.permission import PermissionRepository
from app.models.permission import Permission


class TestPermissionRepositoryGetByCode:
    """get_by_code 方法测试。"""

    async def test_get_by_code_found(self, mock_session, sample_permission):
        """测试找到权限时返回权限实例。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_permission
        mock_session.execute.return_value = mock_result
        
        repo = PermissionRepository(mock_session)
        result = await repo.get_by_code("article:create")
        
        assert result == sample_permission
        mock_session.execute.assert_called_once()

    async def test_get_by_code_not_found(self, mock_session):
        """测试未找到权限时返回 None。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        repo = PermissionRepository(mock_session)
        result = await repo.get_by_code("nonexistent:permission")
        
        assert result is None


class TestPermissionRepositoryFilterByResource:
    """filter_by_resource 方法测试。"""

    async def test_filter_by_resource_found(self, mock_session, sample_permission):
        """测试找到资源权限时返回列表。"""
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [sample_permission]
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        
        repo = PermissionRepository(mock_session)
        result = await repo.filter_by_resource("article")
        
        assert len(result) == 1
        assert result[0] == sample_permission
        mock_session.execute.assert_called_once()

    async def test_filter_by_resource_not_found(self, mock_session):
        """测试未找到资源权限时返回空列表。"""
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        
        repo = PermissionRepository(mock_session)
        result = await repo.filter_by_resource("nonexistent")
        
        assert result == []

    async def test_filter_by_resource_multiple(self, mock_session):
        """测试返回多个权限。"""
        perm1 = MagicMock(spec=Permission)
        perm1.id = 1
        perm1.code = "article:create"
        perm2 = MagicMock(spec=Permission)
        perm2.id = 2
        perm2.code = "article:read"
        
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [perm1, perm2]
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        
        repo = PermissionRepository(mock_session)
        result = await repo.filter_by_resource("article")
        
        assert len(result) == 2


class TestPermissionRepositoryInit:
    """仓库初始化测试。"""

    def test_repository_initializes_with_session(self, mock_session):
        """测试仓库正确初始化。"""
        repo = PermissionRepository(mock_session)
        
        assert repo.session == mock_session
        assert repo.model == Permission
