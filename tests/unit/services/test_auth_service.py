"""
认证服务单元测试。

测试内容：
- register: 用户注册
- login: 用户登录
- refresh: 刷新令牌
- logout: 用户登出

注意：这些是纯单元测试，使用 Mock 验证业务逻辑。
"""

from unittest.mock import AsyncMock, MagicMock, patch
from datetime import timedelta
import pytest

from app.services.auth import AuthService
from app.schemas.auth import LoginRequest, RegisterRequest
from app.utils.exceptions import AuthenticationException, ConflictException


class TestAuthServiceRegister:
    """register 方法测试。"""

    async def test_register_success(self, mock_session, mock_redis, sample_user):
        """测试成功注册新用户。"""
        with patch("app.services.auth.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_username.return_value = None
            mock_repo.get_by_email.return_value = None
            mock_repo.create.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            mock_session.commit = AsyncMock()
            
            service = AuthService(mock_session, mock_redis)
            service.user_repo = mock_repo
            
            request = RegisterRequest(
                username="newuser",
                email="new@example.com",
                password="StrongPass123!"
            )
            result = await service.register(request)
            
            assert result == sample_user
            mock_repo.get_by_username.assert_called_once_with("newuser")
            mock_repo.get_by_email.assert_called_once_with("new@example.com")
            mock_repo.create.assert_called_once()

    async def test_register_username_exists(self, mock_session, mock_redis, sample_user):
        """测试用户名已存在时抛出异常。"""
        with patch("app.services.auth.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_username.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            
            service = AuthService(mock_session, mock_redis)
            service.user_repo = mock_repo
            
            request = RegisterRequest(
                username="testuser",
                email="new@example.com",
                password="StrongPass123!"
            )
            
            with pytest.raises(ConflictException) as exc_info:
                await service.register(request)
            
            assert "用户名已存在" in str(exc_info.value.message)

    async def test_register_email_exists(self, mock_session, mock_redis, sample_user):
        """测试邮箱已存在时抛出异常。"""
        with patch("app.services.auth.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_username.return_value = None
            mock_repo.get_by_email.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            
            service = AuthService(mock_session, mock_redis)
            service.user_repo = mock_repo
            
            request = RegisterRequest(
                username="newuser",
                email="test@example.com",
                password="StrongPass123!"
            )
            
            with pytest.raises(ConflictException) as exc_info:
                await service.register(request)
            
            assert "邮箱已被使用" in str(exc_info.value.message)


class TestAuthServiceLogin:
    """login 方法测试。"""

    async def test_login_success(self, mock_session, mock_redis, sample_user):
        """测试成功登录。"""
        with patch("app.services.auth.UserRepository") as MockUserRepo, \
             patch("app.services.auth.verify_password") as mock_verify, \
             patch("app.services.auth.create_access_token") as mock_access, \
             patch("app.services.auth.create_refresh_token") as mock_refresh:
            
            mock_repo = AsyncMock()
            mock_repo.get_by_username.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            mock_verify.return_value = True
            mock_access.return_value = "access_token_value"
            mock_refresh.return_value = "refresh_token_value"
            
            service = AuthService(mock_session, mock_redis)
            service.user_repo = mock_repo
            
            request = LoginRequest(username="testuser", password="password123")
            result = await service.login(request)
            
            assert result.access_token == "access_token_value"
            assert result.refresh_token == "refresh_token_value"
            assert result.token_type == "bearer"

    async def test_login_user_not_found(self, mock_session, mock_redis):
        """测试用户不存在时抛出异常。"""
        with patch("app.services.auth.UserRepository") as MockUserRepo:
            mock_repo = AsyncMock()
            mock_repo.get_by_username.return_value = None
            MockUserRepo.return_value = mock_repo
            
            service = AuthService(mock_session, mock_redis)
            service.user_repo = mock_repo
            
            request = LoginRequest(username="nonexistent", password="password123")
            
            with pytest.raises(AuthenticationException) as exc_info:
                await service.login(request)
            
            assert "用户名或密码错误" in str(exc_info.value.message)

    async def test_login_wrong_password(self, mock_session, mock_redis, sample_user):
        """测试密码错误时抛出异常。"""
        with patch("app.services.auth.UserRepository") as MockUserRepo, \
             patch("app.services.auth.verify_password") as mock_verify:
            
            mock_repo = AsyncMock()
            mock_repo.get_by_username.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            mock_verify.return_value = False
            
            service = AuthService(mock_session, mock_redis)
            service.user_repo = mock_repo
            
            request = LoginRequest(username="testuser", password="wrongpassword")
            
            with pytest.raises(AuthenticationException) as exc_info:
                await service.login(request)
            
            assert "用户名或密码错误" in str(exc_info.value.message)

    async def test_login_inactive_user(self, mock_session, mock_redis, sample_user):
        """测试用户未激活时抛出异常。"""
        sample_user.is_active = False
        
        with patch("app.services.auth.UserRepository") as MockUserRepo, \
             patch("app.services.auth.verify_password") as mock_verify:
            
            mock_repo = AsyncMock()
            mock_repo.get_by_username.return_value = sample_user
            MockUserRepo.return_value = mock_repo
            mock_verify.return_value = True
            
            service = AuthService(mock_session, mock_redis)
            service.user_repo = mock_repo
            
            request = LoginRequest(username="testuser", password="password123")
            
            with pytest.raises(AuthenticationException) as exc_info:
                await service.login(request)
            
            assert "账户已被禁用" in str(exc_info.value.message)


class TestAuthServiceRefresh:
    """refresh 方法测试。"""

    async def test_refresh_success(self, mock_session, mock_redis):
        """测试成功刷新令牌。"""
        with patch("app.services.auth.decode_token") as mock_decode, \
             patch("app.services.auth.create_access_token") as mock_access, \
             patch("app.services.auth.create_refresh_token") as mock_refresh:
            
            mock_decode.return_value = {"sub": "1", "type": "refresh", "exp": 9999999999}
            mock_redis.get = AsyncMock(return_value=None)
            mock_redis.setex = AsyncMock()
            mock_access.return_value = "new_access_token"
            mock_refresh.return_value = "new_refresh_token"
            
            service = AuthService(mock_session, mock_redis)
            result = await service.refresh("old_refresh_token")
            
            assert result.access_token == "new_access_token"
            assert result.refresh_token == "new_refresh_token"
            mock_redis.setex.assert_called_once()

    async def test_refresh_wrong_token_type(self, mock_session, mock_redis):
        """测试令牌类型错误时抛出异常。"""
        with patch("app.services.auth.decode_token") as mock_decode:
            mock_decode.return_value = {"sub": "1", "type": "access", "exp": 9999999999}
            
            service = AuthService(mock_session, mock_redis)
            
            with pytest.raises(AuthenticationException) as exc_info:
                await service.refresh("access_token_not_refresh")
            
            assert "无效的令牌类型" in str(exc_info.value.message)

    async def test_refresh_blacklisted_token(self, mock_session, mock_redis):
        """测试令牌已被撤销时抛出异常。"""
        with patch("app.services.auth.decode_token") as mock_decode:
            mock_decode.return_value = {"sub": "1", "type": "refresh", "exp": 9999999999}
            mock_redis.get = AsyncMock(return_value="1")
            
            service = AuthService(mock_session, mock_redis)
            
            with pytest.raises(AuthenticationException) as exc_info:
                await service.refresh("blacklisted_token")
            
            assert "刷新令牌已被撤销" in str(exc_info.value.message)


class TestAuthServiceLogout:
    """logout 方法测试。"""

    async def test_logout_success(self, mock_session, mock_redis):
        """测试成功登出。"""
        with patch("app.services.auth.decode_token") as mock_decode:
            mock_decode.return_value = {"sub": "1", "exp": 9999999999}
            mock_redis.setex = AsyncMock()
            
            service = AuthService(mock_session, mock_redis)
            await service.logout("valid_access_token")
            
            mock_redis.setex.assert_called_once()

    async def test_logout_invalid_token(self, mock_session, mock_redis):
        """测试无效令牌登出（不抛出异常）。"""
        import jwt
        with patch("app.services.auth.decode_token") as mock_decode:
            mock_decode.side_effect = jwt.InvalidTokenError("Invalid token")
            
            service = AuthService(mock_session, mock_redis)
            # 不应抛出异常
            await service.logout("invalid_token")


class TestAuthServiceInit:
    """服务初始化测试。"""

    def test_service_initializes_correctly(self, mock_session, mock_redis):
        """测试服务正确初始化。"""
        service = AuthService(mock_session, mock_redis)
        
        assert service.session == mock_session
        assert service.redis == mock_redis
        assert service.user_repo is not None
