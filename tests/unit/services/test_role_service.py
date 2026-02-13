"""
角色服务单元测试。

测试内容：
- get_role: 获取角色详情
- list_roles: 获取角色列表
- create_role: 创建角色
- update_role: 更新角色
- delete_role: 删除角色
- assign_permissions: 分配权限
- remove_permissions: 移除权限

注意：这些是纯单元测试，使用 Mock 验证业务逻辑。
"""

from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from app.services.role import RoleService
from app.schemas.role import RoleCreate, RoleUpdate
from app.utils.exceptions import ConflictException, NotFoundException, ValidationException


class TestRoleServiceGetRole:
    """get_role 方法测试。"""

    async def test_get_role_success(self, mock_session, sample_role):
        """测试成功获取角色。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_with_permissions.return_value = sample_role
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            result = await service.get_role(1)
            
            assert result == sample_role
            mock_repo.get_with_permissions.assert_called_once_with(1)

    async def test_get_role_not_found(self, mock_session):
        """测试角色不存在时抛出异常。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_with_permissions.return_value = None
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.get_role(999)
            
            assert "角色不存在" in str(exc_info.value.message)


class TestRoleServiceListRoles:
    """list_roles 方法测试。"""

    async def test_list_roles_success(self, mock_session, sample_role):
        """测试成功获取角色列表。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_list.return_value = ([sample_role], 1)
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            roles, total = await service.list_roles(page=1, page_size=20)
            
            assert len(roles) == 1
            assert total == 1


class TestRoleServiceCreateRole:
    """create_role 方法测试。"""

    async def test_create_role_success(self, mock_session, sample_role):
        """测试成功创建角色。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_name.return_value = None
            mock_repo.create.return_value = sample_role
            MockRoleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            request = RoleCreate(name="new_role", display_name="新角色", description="新角色描述")
            result = await service.create_role(request)
            
            assert result == sample_role
            mock_repo.create.assert_called_once()

    async def test_create_role_name_exists(self, mock_session, sample_role):
        """测试角色名已存在时抛出异常。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_name.return_value = sample_role
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            request = RoleCreate(name="admin", display_name="管理员", description="管理员角色")
            
            with pytest.raises(ConflictException) as exc_info:
                await service.create_role(request)
            
            assert "角色名已存在" in str(exc_info.value.message)


class TestRoleServiceUpdateRole:
    """update_role 方法测试。"""

    async def test_update_role_success(self, mock_session, sample_role):
        """测试成功更新角色。"""
        sample_role.is_builtin = False
        
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_role
            mock_repo.update.return_value = sample_role
            MockRoleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            request = RoleUpdate(description="更新描述")
            result = await service.update_role(1, request)
            
            assert result == sample_role
            mock_repo.update.assert_called_once()

    async def test_update_role_not_found(self, mock_session):
        """测试角色不存在时抛出异常。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            request = RoleUpdate(description="更新")
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.update_role(999, request)
            
            assert "角色不存在" in str(exc_info.value.message)

    async def test_update_builtin_role(self, mock_session, sample_role):
        """测试更新内置角色时抛出异常。"""
        sample_role.is_builtin = True
        
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_role
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            request = RoleUpdate(description="试图更新内置角色")
            
            with pytest.raises(ValidationException) as exc_info:
                await service.update_role(1, request)
            
            assert "内置角色不可修改" in str(exc_info.value.message)


class TestRoleServiceDeleteRole:
    """delete_role 方法测试。"""

    async def test_delete_role_success(self, mock_session, sample_role):
        """测试成功删除角色。"""
        sample_role.is_builtin = False
        
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_role
            mock_repo.soft_delete.return_value = None
            MockRoleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            await service.delete_role(1)
            
            mock_repo.soft_delete.assert_called_once_with(sample_role)

    async def test_delete_role_not_found(self, mock_session):
        """测试删除不存在的角色时抛出异常。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.delete_role(999)
            
            assert "角色不存在" in str(exc_info.value.message)

    async def test_delete_builtin_role(self, mock_session, sample_role):
        """测试删除内置角色时抛出异常。"""
        sample_role.is_builtin = True
        
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_role
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            with pytest.raises(ValidationException) as exc_info:
                await service.delete_role(1)
            
            assert "内置角色不可删除" in str(exc_info.value.message)


class TestRoleServiceAssignPermissions:
    """assign_permissions 方法测试。"""

    async def test_assign_permissions_success(self, mock_session, sample_role):
        """测试成功分配权限。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_role
            mock_repo.assign_permissions.return_value = None
            mock_repo.get_with_permissions.return_value = sample_role
            MockRoleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            result = await service.assign_permissions(1, [1, 2, 3])
            
            assert result == sample_role
            mock_repo.assign_permissions.assert_called_once()

    async def test_assign_permissions_role_not_found(self, mock_session):
        """测试角色不存在时抛出异常。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.assign_permissions(999, [1, 2])
            
            assert "角色不存在" in str(exc_info.value.message)


class TestRoleServiceRemovePermissions:
    """remove_permissions 方法测试。"""

    async def test_remove_permissions_success(self, mock_session, sample_role):
        """测试成功移除权限。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_role
            mock_repo.remove_permissions.return_value = None
            mock_repo.get_with_permissions.return_value = sample_role
            MockRoleRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            result = await service.remove_permissions(1, [1, 2])
            
            assert result == sample_role
            mock_repo.remove_permissions.assert_called_once()

    async def test_remove_permissions_role_not_found(self, mock_session):
        """测试角色不存在时抛出异常。"""
        with patch("app.services.role.RoleRepository") as MockRoleRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockRoleRepo.return_value = mock_repo
            
            service = RoleService(mock_session)
            service.role_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.remove_permissions(999, [1])
            
            assert "角色不存在" in str(exc_info.value.message)


class TestRoleServiceInit:
    """服务初始化测试。"""

    def test_service_initializes_correctly(self, mock_session):
        """测试服务正确初始化。"""
        service = RoleService(mock_session)
        
        assert service.session == mock_session
        assert service.role_repo is not None
