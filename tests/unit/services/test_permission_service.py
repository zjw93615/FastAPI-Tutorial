"""
权限服务单元测试。

测试内容：
- get_permission: 获取权限详情
- list_permissions: 获取权限列表
- create_permission: 创建权限
- filter_by_resource: 按资源筛选权限

注意：这些是纯单元测试，使用 Mock 验证业务逻辑。
"""

from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from app.services.permission import PermissionService
from app.schemas.permission import PermissionCreate
from app.utils.exceptions import ConflictException, NotFoundException


class TestPermissionServiceGetPermission:
    """get_permission 方法测试。"""

    async def test_get_permission_success(self, mock_session, sample_permission):
        """测试成功获取权限。"""
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_permission
            MockPermRepo.return_value = mock_repo
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            result = await service.get_permission(1)
            
            assert result == sample_permission
            mock_repo.get_by_id.assert_called_once_with(1)

    async def test_get_permission_not_found(self, mock_session):
        """测试权限不存在时抛出异常。"""
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockPermRepo.return_value = mock_repo
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.get_permission(999)
            
            assert "权限不存在" in str(exc_info.value.message)


class TestPermissionServiceListPermissions:
    """list_permissions 方法测试。"""

    async def test_list_permissions_success(self, mock_session, sample_permission):
        """测试成功获取权限列表。"""
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.get_list.return_value = ([sample_permission], 1)
            MockPermRepo.return_value = mock_repo
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            perms, total = await service.list_permissions(page=1, page_size=100)
            
            assert len(perms) == 1
            assert total == 1

    async def test_list_permissions_empty(self, mock_session):
        """测试空权限列表。"""
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.get_list.return_value = ([], 0)
            MockPermRepo.return_value = mock_repo
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            perms, total = await service.list_permissions()
            
            assert perms == []
            assert total == 0


class TestPermissionServiceCreatePermission:
    """create_permission 方法测试。"""

    async def test_create_permission_success(self, mock_session, sample_permission):
        """测试成功创建权限。"""
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_code.return_value = None
            mock_repo.create.return_value = sample_permission
            MockPermRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            request = PermissionCreate(
                code="article:delete",
                display_name="删除文章",
                description="允许删除文章"
            )
            result = await service.create_permission(request)
            
            assert result == sample_permission
            mock_repo.create.assert_called_once()

    async def test_create_permission_code_exists(self, mock_session, sample_permission):
        """测试权限代码已存在时抛出异常。"""
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_code.return_value = sample_permission
            MockPermRepo.return_value = mock_repo
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            request = PermissionCreate(
                code="article:create",
                display_name="创建文章",
                description="允许创建文章"
            )
            
            with pytest.raises(ConflictException) as exc_info:
                await service.create_permission(request)
            
            assert "权限代码已存在" in str(exc_info.value.message)


class TestPermissionServiceFilterByResource:
    """filter_by_resource 方法测试。"""

    async def test_filter_by_resource_found(self, mock_session, sample_permission):
        """测试找到资源权限。"""
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.filter_by_resource.return_value = [sample_permission]
            MockPermRepo.return_value = mock_repo
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            result = await service.filter_by_resource("article")
            
            assert len(result) == 1
            assert result[0] == sample_permission
            mock_repo.filter_by_resource.assert_called_once_with("article")

    async def test_filter_by_resource_not_found(self, mock_session):
        """测试未找到资源权限返回空列表。"""
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.filter_by_resource.return_value = []
            MockPermRepo.return_value = mock_repo
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            result = await service.filter_by_resource("nonexistent")
            
            assert result == []

    async def test_filter_by_resource_multiple(self, mock_session):
        """测试返回多个权限。"""
        perm1 = MagicMock()
        perm1.code = "article:create"
        perm2 = MagicMock()
        perm2.code = "article:read"
        
        with patch("app.services.permission.PermissionRepository") as MockPermRepo:
            mock_repo = AsyncMock()
            mock_repo.filter_by_resource.return_value = [perm1, perm2]
            MockPermRepo.return_value = mock_repo
            
            service = PermissionService(mock_session)
            service.perm_repo = mock_repo
            
            result = await service.filter_by_resource("article")
            
            assert len(result) == 2


class TestPermissionServiceInit:
    """服务初始化测试。"""

    def test_service_initializes_correctly(self, mock_session):
        """测试服务正确初始化。"""
        service = PermissionService(mock_session)
        
        assert service.session == mock_session
        assert service.perm_repo is not None
