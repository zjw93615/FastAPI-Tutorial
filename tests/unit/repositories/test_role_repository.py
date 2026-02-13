"""
角色仓库单元测试。

测试内容：
- get_by_name: 按名称查找角色
- get_with_permissions: 获取角色详情（含权限）
- assign_permissions: 分配权限
- remove_permissions: 移除权限

注意：这些是纯单元测试，使用 Mock 验证方法调用逻辑。
"""

from unittest.mock import AsyncMock, MagicMock
import pytest

from app.repositories.role import RoleRepository
from app.models.role import Role
from app.models.permission import Permission


class TestRoleRepositoryGetByName:
    """get_by_name 方法测试。"""

    async def test_get_by_name_found(self, mock_session, sample_role):
        """测试找到角色时返回角色实例。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_role
        mock_session.execute.return_value = mock_result
        
        repo = RoleRepository(mock_session)
        result = await repo.get_by_name("admin")
        
        assert result == sample_role
        mock_session.execute.assert_called_once()

    async def test_get_by_name_not_found(self, mock_session):
        """测试未找到角色时返回 None。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        repo = RoleRepository(mock_session)
        result = await repo.get_by_name("nonexistent")
        
        assert result is None


class TestRoleRepositoryGetWithPermissions:
    """get_with_permissions 方法测试。"""

    async def test_get_with_permissions_found(self, mock_session, sample_role):
        """测试找到角色时返回带权限的角色。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = sample_role
        mock_session.execute.return_value = mock_result
        
        repo = RoleRepository(mock_session)
        result = await repo.get_with_permissions(1)
        
        assert result == sample_role

    async def test_get_with_permissions_not_found(self, mock_session):
        """测试未找到角色时返回 None。"""
        mock_result = MagicMock()
        mock_result.scalar_one_or_none.return_value = None
        mock_session.execute.return_value = mock_result
        
        repo = RoleRepository(mock_session)
        result = await repo.get_with_permissions(999)
        
        assert result is None


class TestRoleRepositoryAssignPermissions:
    """assign_permissions 方法测试。"""

    async def test_assign_permissions_success(self, mock_session, sample_role, sample_permission):
        """测试成功分配权限。"""
        # 模拟权限查询结果
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = [sample_permission]
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        mock_session.flush = AsyncMock()
        
        # 设置角色的权限列表为空
        sample_role.permissions = []
        
        repo = RoleRepository(mock_session)
        await repo.assign_permissions(sample_role, [1])
        
        # 验证权限被添加
        assert len(sample_role.permissions) == 1
        assert sample_role.permissions[0] == sample_permission
        mock_session.flush.assert_called_once()

    async def test_assign_permissions_empty_list(self, mock_session, sample_role):
        """测试分配空权限列表。"""
        mock_result = MagicMock()
        mock_scalars = MagicMock()
        mock_scalars.all.return_value = []
        mock_result.scalars.return_value = mock_scalars
        mock_session.execute.return_value = mock_result
        mock_session.flush = AsyncMock()
        
        sample_role.permissions = []
        
        repo = RoleRepository(mock_session)
        await repo.assign_permissions(sample_role, [])
        
        assert sample_role.permissions == []


class TestRoleRepositoryRemovePermissions:
    """remove_permissions 方法测试。"""

    async def test_remove_permissions_success(self, mock_session, sample_role, sample_permission):
        """测试成功移除权限。"""
        mock_session.flush = AsyncMock()
        
        # 设置角色已有权限
        sample_role.permissions = [sample_permission]
        
        repo = RoleRepository(mock_session)
        await repo.remove_permissions(sample_role, [sample_permission.id])
        
        # 验证权限被移除
        assert len(sample_role.permissions) == 0
        mock_session.flush.assert_called_once()

    async def test_remove_permissions_not_in_list(self, mock_session, sample_role, sample_permission):
        """测试移除不存在的权限。"""
        mock_session.flush = AsyncMock()
        
        sample_role.permissions = [sample_permission]
        
        repo = RoleRepository(mock_session)
        await repo.remove_permissions(sample_role, [999])
        
        # 权限不变
        assert len(sample_role.permissions) == 1


class TestRoleRepositoryInit:
    """仓库初始化测试。"""

    def test_repository_initializes_with_session(self, mock_session):
        """测试仓库正确初始化。"""
        repo = RoleRepository(mock_session)
        
        assert repo.session == mock_session
        assert repo.model == Role
