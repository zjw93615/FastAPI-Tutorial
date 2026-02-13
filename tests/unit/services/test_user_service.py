"""
用户服务单元测试。

测试内容：
- get_profile: 获取用户资料
- update_profile: 更新用户资料
- change_password: 修改密码
- get_user_roles: 获取用户角色

注意：这些是纯单元测试，使用 Mock 验证业务逻辑。
"""

from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from app.services.user import UserService
from app.schemas.user import PasswordChangeRequest, UserUpdateRequest
from app.utils.exceptions import AuthenticationException, ConflictException, NotFoundException


class TestUserServiceGetProfile:
    """get_profile 方法测试。"""

    async def test_get_profile_success(self, mock_session, sample_user):
        """测试成功获取用户资料。"""
        with patch("app.services.user.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            result = await service.get_profile(1)
            
            assert result == sample_user
            mock_repo.get_by_id.assert_called_once_with(1)

    async def test_get_profile_not_found(self, mock_session):
        """测试用户不存在时抛出异常。"""
        with patch("app.services.user.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockUserRepo.return_value = mock_repo
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.get_profile(999)
            
            assert "用户不存在" in str(exc_info.value.message)


class TestUserServiceUpdateProfile:
    """update_profile 方法测试。"""

    async def test_update_profile_success(self, mock_session, sample_user):
        """测试成功更新用户资料。"""
        with patch("app.services.user.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_user
            mock_repo.update.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            request = UserUpdateRequest(avatar="https://example.com/new-avatar.jpg")
            result = await service.update_profile(1, request)
            
            assert result == sample_user
            mock_repo.update.assert_called_once()

    async def test_update_profile_user_not_found(self, mock_session):
        """测试更新不存在的用户时抛出异常。"""
        with patch("app.services.user.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockUserRepo.return_value = mock_repo
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            request = UserUpdateRequest(avatar="https://example.com/avatar.jpg")
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.update_profile(999, request)
            
            assert "用户不存在" in str(exc_info.value.message)

    async def test_update_profile_email_conflict(self, mock_session, sample_user):
        """测试邮箱冲突时抛出异常。"""
        another_user = MagicMock()
        another_user.id = 2
        another_user.email = "another@example.com"
        
        with patch("app.services.user.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_user
            mock_repo.get_by_email.return_value = another_user
            MockUserRepo.return_value = mock_repo
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            request = UserUpdateRequest(email="another@example.com")
            
            with pytest.raises(ConflictException) as exc_info:
                await service.update_profile(1, request)
            
            assert "邮箱已被使用" in str(exc_info.value.message)


class TestUserServiceChangePassword:
    """change_password 方法测试。"""

    async def test_change_password_success(self, mock_session, sample_user):
        """测试成功修改密码。"""
        with patch("app.services.user.UserRepository") as MockUserRepo, \
             patch("app.services.user.verify_password") as mock_verify, \
             patch("app.services.user.hash_password") as mock_hash:
            
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_user
            mock_repo.update.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            mock_verify.return_value = True
            mock_hash.return_value = "new_hashed_password"
            mock_session.commit = AsyncMock()
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            request = PasswordChangeRequest(
                old_password="oldpass123",
                new_password="NewPass456!"
            )
            await service.change_password(1, request)
            
            mock_repo.update.assert_called_once()
            mock_session.commit.assert_called_once()

    async def test_change_password_user_not_found(self, mock_session):
        """测试用户不存在时抛出异常。"""
        with patch("app.services.user.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = None
            MockUserRepo.return_value = mock_repo
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            request = PasswordChangeRequest(
                old_password="oldpass123",
                new_password="NewPass456!"
            )
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.change_password(999, request)
            
            assert "用户不存在" in str(exc_info.value.message)

    async def test_change_password_wrong_old_password(self, mock_session, sample_user):
        """测试旧密码错误时抛出异常。"""
        with patch("app.services.user.UserRepository") as MockUserRepo, \
             patch("app.services.user.verify_password") as mock_verify:
            
            mock_repo = AsyncMock()
            mock_repo.get_by_id.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            mock_verify.return_value = False
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            request = PasswordChangeRequest(
                old_password="wrongoldpass",
                new_password="NewPass456!"
            )
            
            with pytest.raises(AuthenticationException) as exc_info:
                await service.change_password(1, request)
            
            assert "原密码错误" in str(exc_info.value.message)


class TestUserServiceGetUserRoles:
    """get_user_roles 方法测试。"""

    async def test_get_user_roles_success(self, mock_session, sample_user):
        """测试成功获取用户角色。"""
        with patch("app.services.user.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_with_roles_and_permissions.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            result = await service.get_user_roles(1)
            
            assert result == sample_user
            mock_repo.get_with_roles_and_permissions.assert_called_once_with(1)

    async def test_get_user_roles_not_found(self, mock_session):
        """测试用户不存在时抛出异常。"""
        with patch("app.services.user.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_with_roles_and_permissions.return_value = None
            MockUserRepo.return_value = mock_repo
            
            service = UserService(mock_session)
            service.user_repo = mock_repo
            
            with pytest.raises(NotFoundException) as exc_info:
                await service.get_user_roles(999)
            
            assert "用户不存在" in str(exc_info.value.message)


class TestUserServiceInit:
    """服务初始化测试。"""

    def test_service_initializes_correctly(self, mock_session):
        """测试服务正确初始化。"""
        service = UserService(mock_session)
        
        assert service.session == mock_session
        assert service.user_repo is not None
