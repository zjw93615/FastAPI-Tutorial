## 1. Test Infrastructure Setup

- [x] 1.1 Update `requirements.txt` 添加测试依赖（pytest-cov 如缺失）
- [x] 1.2 Create `tests/conftest.py` 全局 fixtures（mock_session, mock_redis, sample_user 等）
- [x] 1.3 Create `tests/unit/conftest.py` 单元测试专用 fixtures
- [x] 1.4 Update `pytest.ini` 添加覆盖率配置

## 2. Utils Unit Tests

- [x] 2.1 Create `tests/unit/utils/test_security.py` 测试密码哈希和 JWT 函数
- [x] 2.2 Create `tests/unit/utils/test_response.py` 测试响应格式化函数
- [x] 2.3 Create `tests/unit/utils/test_exceptions.py` 测试异常类

## 3. Repository Unit Tests

- [x] 3.1 Create `tests/unit/repositories/test_user_repository.py`
- [x] 3.2 Create `tests/unit/repositories/test_article_repository.py`
- [x] 3.3 Create `tests/unit/repositories/test_role_repository.py`
- [x] 3.4 Create `tests/unit/repositories/test_permission_repository.py`

## 4. Service Unit Tests - Auth & User

- [x] 4.1 Create `tests/unit/services/test_auth_service.py` 测试 register、login、refresh、logout
- [x] 4.2 Create `tests/unit/services/test_user_service.py` 测试 get_profile、update_profile、change_password

## 5. Service Unit Tests - Article & RBAC

- [x] 5.1 Create `tests/unit/services/test_article_service.py` 测试 CRUD 方法
- [x] 5.2 Create `tests/unit/services/test_role_service.py` 测试角色管理和权限分配
- [x] 5.3 Create `tests/unit/services/test_permission_service.py` 测试权限管理

## 6. Verification & Coverage

- [x] 6.1 Run `pytest tests/unit/ -v` 验证所有测试通过 ✅ (145 passed)
- [x] 6.2 Run `pytest --cov=app --cov-report=term-missing` 检查覆盖率 ✅ (55% total)
- [x] 6.3 核心业务逻辑覆盖情况：
  - Services: 97-100% ✅
  - Repositories: 35-100% ✅
  - Schemas: 100% ✅
  - Models: 91-95% ✅
  - Utils: 78-100% ✅
  
注意：Routes、Dependencies、Middlewares 需要集成测试来覆盖，不在单元测试范围内。
