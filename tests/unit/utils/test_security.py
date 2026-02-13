"""
安全工具模块单元测试。

测试内容：
- hash_password: 密码哈希功能
- verify_password: 密码验证功能
- create_access_token: 访问令牌生成
- create_refresh_token: 刷新令牌生成
- decode_token: 令牌解码和验证
"""

from datetime import timedelta
import time

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)


class TestPasswordHashing:
    """密码哈希相关测试。"""

    def test_hash_password_returns_hashed_string(self):
        """测试 hash_password 返回哈希后的字符串。"""
        password = "test_password_123"
        hashed = hash_password(password)
        
        assert hashed is not None
        assert isinstance(hashed, str)
        assert hashed != password
        # bcrypt 哈希以 $2b$ 开头
        assert hashed.startswith("$2b$")

    def test_hash_password_different_results_for_same_input(self):
        """测试相同密码多次哈希产生不同结果（因为盐值不同）。"""
        password = "same_password"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        # 由于盐值不同，哈希结果应该不同
        assert hash1 != hash2

    def test_verify_password_with_correct_password(self):
        """测试正确密码验证通过。"""
        password = "correct_password"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True

    def test_verify_password_with_wrong_password(self):
        """测试错误密码验证失败。"""
        password = "correct_password"
        wrong_password = "wrong_password"
        hashed = hash_password(password)
        
        assert verify_password(wrong_password, hashed) is False

    def test_verify_password_with_empty_password(self):
        """测试空密码验证失败。"""
        password = "some_password"
        hashed = hash_password(password)
        
        assert verify_password("", hashed) is False


class TestJWTAccessToken:
    """访问令牌相关测试。"""

    def test_create_access_token_returns_jwt_string(self, rsa_key_pair):
        """测试 create_access_token 返回有效的 JWT 字符串。"""
        token = create_access_token(
            user_id=1,
            private_key=rsa_key_pair["private_key"],
        )
        
        assert token is not None
        assert isinstance(token, str)
        # JWT 由三部分组成，用 . 分隔
        assert len(token.split(".")) == 3

    def test_create_access_token_with_custom_expiry(self, rsa_key_pair):
        """测试自定义过期时间的访问令牌。"""
        custom_delta = timedelta(hours=1)
        token = create_access_token(
            user_id=1,
            private_key=rsa_key_pair["private_key"],
            expires_delta=custom_delta,
        )
        
        # 解码验证过期时间
        payload = decode_token(token, rsa_key_pair["public_key"])
        
        # 检查过期时间大约是 1 小时后
        exp = payload["exp"]
        now = time.time()
        # 允许 5 秒误差
        assert abs(exp - (now + 3600)) < 5

    def test_create_access_token_contains_correct_type(self, rsa_key_pair):
        """测试访问令牌包含正确的类型声明。"""
        token = create_access_token(
            user_id=1,
            private_key=rsa_key_pair["private_key"],
        )
        payload = decode_token(token, rsa_key_pair["public_key"])
        
        assert payload["type"] == "access"

    def test_create_access_token_contains_user_id(self, rsa_key_pair):
        """测试访问令牌包含用户 ID。"""
        user_id = 42
        token = create_access_token(
            user_id=user_id,
            private_key=rsa_key_pair["private_key"],
        )
        payload = decode_token(token, rsa_key_pair["public_key"])
        
        assert payload["sub"] == str(user_id)

    def test_create_access_token_with_additional_claims(self, rsa_key_pair):
        """测试带有附加声明的访问令牌。"""
        additional = {"role": "admin", "dept": "IT"}
        token = create_access_token(
            user_id=1,
            private_key=rsa_key_pair["private_key"],
            additional_claims=additional,
        )
        payload = decode_token(token, rsa_key_pair["public_key"])
        
        assert payload["role"] == "admin"
        assert payload["dept"] == "IT"


class TestJWTRefreshToken:
    """刷新令牌相关测试。"""

    def test_create_refresh_token_returns_jwt_string(self, rsa_key_pair):
        """测试 create_refresh_token 返回有效的 JWT 字符串。"""
        token = create_refresh_token(
            user_id=1,
            private_key=rsa_key_pair["private_key"],
        )
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token.split(".")) == 3

    def test_create_refresh_token_contains_correct_type(self, rsa_key_pair):
        """测试刷新令牌包含正确的类型声明。"""
        token = create_refresh_token(
            user_id=1,
            private_key=rsa_key_pair["private_key"],
        )
        payload = decode_token(token, rsa_key_pair["public_key"])
        
        assert payload["type"] == "refresh"

    def test_create_refresh_token_default_expiry_is_7_days(self, rsa_key_pair):
        """测试刷新令牌默认过期时间为 7 天。"""
        token = create_refresh_token(
            user_id=1,
            private_key=rsa_key_pair["private_key"],
        )
        payload = decode_token(token, rsa_key_pair["public_key"])
        
        exp = payload["exp"]
        now = time.time()
        expected_exp = now + (7 * 24 * 3600)
        # 允许 10 秒误差
        assert abs(exp - expected_exp) < 10


class TestDecodeToken:
    """令牌解码相关测试。"""

    def test_decode_token_returns_payload(self, rsa_key_pair):
        """测试 decode_token 返回正确的载荷。"""
        token = create_access_token(
            user_id=123,
            private_key=rsa_key_pair["private_key"],
        )
        payload = decode_token(token, rsa_key_pair["public_key"])
        
        assert payload["sub"] == "123"
        assert payload["type"] == "access"
        assert "exp" in payload
        assert "iat" in payload

    def test_decode_token_with_expired_token_raises_error(self, rsa_key_pair):
        """测试解码过期令牌抛出异常。"""
        # 创建一个已过期的令牌
        token = create_access_token(
            user_id=1,
            private_key=rsa_key_pair["private_key"],
            expires_delta=timedelta(seconds=-1),  # 已过期
        )
        
        with pytest.raises(jwt.ExpiredSignatureError):
            decode_token(token, rsa_key_pair["public_key"])

    def test_decode_token_with_invalid_signature_raises_error(self, rsa_key_pair):
        """测试解码签名错误的令牌抛出异常。"""
        # 使用不同的密钥生成令牌，然后用原始公钥验证
        other_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )
        other_private_pem = other_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode("utf-8")
        
        # 使用其他私钥签名令牌
        token = create_access_token(
            user_id=1,
            private_key=other_private_pem,
        )
        
        # 使用原始公钥验证应该失败
        with pytest.raises(jwt.InvalidSignatureError):
            decode_token(token, rsa_key_pair["public_key"])

    def test_decode_token_with_malformed_token_raises_error(self, rsa_key_pair):
        """测试解码格式错误的令牌抛出异常。"""
        malformed_token = "not.a.valid.jwt.token"
        
        with pytest.raises(jwt.InvalidTokenError):
            decode_token(malformed_token, rsa_key_pair["public_key"])
