"""
异常类模块单元测试。

测试内容：
- AppException: 基础异常类
- AuthenticationException: 认证异常
- AuthorizationException: 授权异常
- NotFoundException: 资源不存在异常
- ConflictException: 资源冲突异常
- ValidationException: 验证异常
- InternalServerException: 内部服务器异常
"""

import pytest

from app.utils.exceptions import (
    AppException,
    AuthenticationException,
    AuthorizationException,
    NotFoundException,
    ConflictException,
    ValidationException,
    InternalServerException,
)
from app.utils.error_codes import ErrorCode


class TestAppException:
    """基础异常类测试。"""

    def test_app_exception_default_values(self):
        """测试 AppException 默认值。"""
        exc = AppException()
        
        assert exc.message == "发生错误"
        assert exc.code == ErrorCode.INTERNAL_SERVER_ERROR
        assert exc.status_code == 500
        assert exc.details is None

    def test_app_exception_custom_values(self):
        """测试 AppException 自定义值。"""
        exc = AppException(
            message="自定义错误",
            code=1001,
            status_code=400,
            details={"field": "test"},
        )
        
        assert exc.message == "自定义错误"
        assert exc.code == 1001
        assert exc.status_code == 400
        assert exc.details == {"field": "test"}

    def test_app_exception_inherits_from_exception(self):
        """测试 AppException 继承自 Exception。"""
        exc = AppException(message="测试")
        
        assert isinstance(exc, Exception)
        assert str(exc) == "测试"


class TestAuthenticationException:
    """认证异常测试。"""

    def test_authentication_exception_default_values(self):
        """测试 AuthenticationException 默认值。"""
        exc = AuthenticationException()
        
        assert exc.message == "认证失败"
        assert exc.code == ErrorCode.INVALID_CREDENTIALS
        assert exc.status_code == 401
        assert exc.details is None

    def test_authentication_exception_custom_message(self):
        """测试 AuthenticationException 自定义消息。"""
        exc = AuthenticationException(
            message="令牌已过期",
            code=ErrorCode.TOKEN_EXPIRED,
        )
        
        assert exc.message == "令牌已过期"
        assert exc.code == ErrorCode.TOKEN_EXPIRED
        assert exc.status_code == 401

    def test_authentication_exception_with_details(self):
        """测试 AuthenticationException 带详情。"""
        details = {"reason": "token_expired"}
        exc = AuthenticationException(details=details)
        
        assert exc.details == details


class TestAuthorizationException:
    """授权异常测试。"""

    def test_authorization_exception_default_values(self):
        """测试 AuthorizationException 默认值。"""
        exc = AuthorizationException()
        
        assert exc.message == "权限不足"
        assert exc.code == ErrorCode.INSUFFICIENT_PERMISSIONS
        assert exc.status_code == 403
        assert exc.details is None

    def test_authorization_exception_custom_values(self):
        """测试 AuthorizationException 自定义值。"""
        exc = AuthorizationException(
            message="无权访问此资源",
            details={"required_role": "admin"},
        )
        
        assert exc.message == "无权访问此资源"
        assert exc.status_code == 403
        assert exc.details == {"required_role": "admin"}


class TestNotFoundException:
    """资源不存在异常测试。"""

    def test_not_found_exception_default_values(self):
        """测试 NotFoundException 默认值。"""
        exc = NotFoundException()
        
        assert exc.message == "资源不存在"
        assert exc.code == ErrorCode.RESOURCE_NOT_FOUND
        assert exc.status_code == 404

    def test_not_found_exception_custom_message(self):
        """测试 NotFoundException 自定义消息。"""
        exc = NotFoundException(
            message="用户不存在",
            code=ErrorCode.USER_NOT_FOUND,
            details={"user_id": 123},
        )
        
        assert exc.message == "用户不存在"
        assert exc.code == ErrorCode.USER_NOT_FOUND
        assert exc.details == {"user_id": 123}


class TestConflictException:
    """资源冲突异常测试。"""

    def test_conflict_exception_default_values(self):
        """测试 ConflictException 默认值。"""
        exc = ConflictException()
        
        assert exc.message == "资源冲突"
        assert exc.code == ErrorCode.CONFLICT_ERROR
        assert exc.status_code == 409

    def test_conflict_exception_custom_values(self):
        """测试 ConflictException 自定义值。"""
        exc = ConflictException(
            message="用户名已存在",
            code=ErrorCode.USERNAME_TAKEN,
            details={"username": "testuser"},
        )
        
        assert exc.message == "用户名已存在"
        assert exc.code == ErrorCode.USERNAME_TAKEN
        assert exc.details == {"username": "testuser"}


class TestValidationException:
    """验证异常测试。"""

    def test_validation_exception_default_values(self):
        """测试 ValidationException 默认值。"""
        exc = ValidationException()
        
        assert exc.message == "验证失败"
        assert exc.code == ErrorCode.VALIDATION_ERROR
        assert exc.status_code == 422

    def test_validation_exception_with_field_errors(self):
        """测试 ValidationException 带字段错误详情。"""
        field_errors = [
            {"field": "email", "error": "格式不正确"},
            {"field": "password", "error": "长度不足"},
        ]
        exc = ValidationException(
            message="请求参数验证失败",
            details=field_errors,
        )
        
        assert exc.message == "请求参数验证失败"
        assert exc.details == field_errors


class TestInternalServerException:
    """内部服务器异常测试。"""

    def test_internal_server_exception_default_values(self):
        """测试 InternalServerException 默认值。"""
        exc = InternalServerException()
        
        assert exc.message == "服务器内部错误"
        assert exc.code == ErrorCode.INTERNAL_SERVER_ERROR
        assert exc.status_code == 500

    def test_internal_server_exception_custom_values(self):
        """测试 InternalServerException 自定义值。"""
        exc = InternalServerException(
            message="数据库连接失败",
            details={"error": "Connection refused"},
        )
        
        assert exc.message == "数据库连接失败"
        assert exc.details == {"error": "Connection refused"}


class TestExceptionInheritance:
    """异常继承关系测试。"""

    def test_all_exceptions_inherit_from_app_exception(self):
        """测试所有自定义异常都继承自 AppException。"""
        exceptions = [
            AuthenticationException(),
            AuthorizationException(),
            NotFoundException(),
            ConflictException(),
            ValidationException(),
            InternalServerException(),
        ]
        
        for exc in exceptions:
            assert isinstance(exc, AppException)
            assert isinstance(exc, Exception)

    def test_exceptions_can_be_raised_and_caught(self):
        """测试异常可以被抛出和捕获。"""
        with pytest.raises(AuthenticationException) as exc_info:
            raise AuthenticationException(message="测试抛出")
        
        assert exc_info.value.message == "测试抛出"
        assert exc_info.value.status_code == 401

    def test_exceptions_can_be_caught_by_base_class(self):
        """测试异常可以被基类捕获。"""
        with pytest.raises(AppException) as exc_info:
            raise NotFoundException(message="资源未找到")
        
        assert exc_info.value.status_code == 404
