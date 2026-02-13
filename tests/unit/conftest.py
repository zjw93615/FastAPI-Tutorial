"""
单元测试专用 Fixtures。

本模块提供单元测试特有的 fixtures，主要用于：
- Repository 测试的 Mock 配置
- Service 测试的依赖 Mock
- 请求上下文的 Mock

这些 fixtures 与全局 conftest.py 中的 fixtures 配合使用。
"""

from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from app.repositories.user import UserRepository
from app.repositories.article import ArticleRepository
from app.repositories.role import RoleRepository
from app.repositories.permission import PermissionRepository


# ==================== Repository Mock Fixtures ====================

@pytest.fixture
def mock_user_repository() -> AsyncMock:
    """
    创建模拟的用户仓库。
    
    Returns:
        AsyncMock: 模拟的 UserRepository
    """
    repo = AsyncMock(spec=UserRepository)
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_username = AsyncMock(return_value=None)
    repo.get_by_email = AsyncMock(return_value=None)
    repo.create = AsyncMock()
    repo.update = AsyncMock()
    repo.delete = AsyncMock()
    repo.get_with_roles_and_permissions = AsyncMock(return_value=None)
    return repo


@pytest.fixture
def mock_article_repository() -> AsyncMock:
    """
    创建模拟的文章仓库。
    
    Returns:
        AsyncMock: 模拟的 ArticleRepository
    """
    repo = AsyncMock(spec=ArticleRepository)
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_all = AsyncMock(return_value=([], 0))
    repo.create = AsyncMock()
    repo.update = AsyncMock()
    repo.delete = AsyncMock()
    return repo


@pytest.fixture
def mock_role_repository() -> AsyncMock:
    """
    创建模拟的角色仓库。
    
    Returns:
        AsyncMock: 模拟的 RoleRepository
    """
    repo = AsyncMock(spec=RoleRepository)
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_name = AsyncMock(return_value=None)
    repo.get_all = AsyncMock(return_value=([], 0))
    repo.create = AsyncMock()
    repo.update = AsyncMock()
    repo.delete = AsyncMock()
    repo.get_with_permissions = AsyncMock(return_value=None)
    return repo


@pytest.fixture
def mock_permission_repository() -> AsyncMock:
    """
    创建模拟的权限仓库。
    
    Returns:
        AsyncMock: 模拟的 PermissionRepository
    """
    repo = AsyncMock(spec=PermissionRepository)
    repo.get_by_id = AsyncMock(return_value=None)
    repo.get_by_ids = AsyncMock(return_value=[])
    repo.get_all = AsyncMock(return_value=([], 0))
    repo.create = AsyncMock()
    repo.filter_by_resource = AsyncMock(return_value=[])
    return repo


# ==================== Context Mock Fixtures ====================

@pytest.fixture
def mock_request_context():
    """
    模拟请求上下文。
    
    用于测试依赖于 request_id 或 user_id 上下文的函数。
    
    Yields:
        tuple: (mock_get_request_id, mock_get_user_id)
    """
    with patch("app.utils.context.get_request_id", return_value="test-request-id") as mock_req_id, \
         patch("app.utils.context.get_user_id", return_value=1) as mock_user_id:
        yield mock_req_id, mock_user_id
