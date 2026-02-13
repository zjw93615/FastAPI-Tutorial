## ADDED Requirements

### Requirement: Test Infrastructure Configuration
项目 SHALL 提供完整的测试基础设施配置，包括全局 fixtures、pytest 配置和测试依赖。

#### Scenario: Global fixtures available
- **WHEN** 开发者编写单元测试
- **THEN** 可从 `tests/conftest.py` 导入 mock_session、mock_redis 等全局 fixtures

#### Scenario: Pytest configuration
- **WHEN** 运行 `pytest` 命令
- **THEN** 测试框架 SHALL 自动发现 `tests/` 下所有 `test_*.py` 文件并执行

### Requirement: Service Layer Unit Tests
系统 SHALL 为每个 Service 类提供对应的单元测试文件，覆盖所有公开方法。

#### Scenario: AuthService tests
- **WHEN** 运行 AuthService 单元测试
- **THEN** SHALL 验证 register、login、refresh、logout 方法的业务逻辑

#### Scenario: UserService tests
- **WHEN** 运行 UserService 单元测试
- **THEN** SHALL 验证 get_profile、update_profile、change_password 方法的业务逻辑

#### Scenario: ArticleService tests
- **WHEN** 运行 ArticleService 单元测试
- **THEN** SHALL 验证 create_article、get_article、update_article、delete_article、list_articles 方法的业务逻辑

#### Scenario: RoleService tests
- **WHEN** 运行 RoleService 单元测试
- **THEN** SHALL 验证 create_role、get_role、update_role、delete_role、assign_permissions、remove_permissions 方法的业务逻辑

#### Scenario: PermissionService tests
- **WHEN** 运行 PermissionService 单元测试
- **THEN** SHALL 验证 create_permission、get_permission、list_permissions、filter_by_resource 方法的业务逻辑

### Requirement: Utils Function Unit Tests
系统 SHALL 为核心工具函数提供单元测试覆盖。

#### Scenario: Security utils tests
- **WHEN** 运行 security 模块单元测试
- **THEN** SHALL 验证 hash_password、verify_password、create_access_token、create_refresh_token、decode_token 函数

#### Scenario: Response utils tests
- **WHEN** 运行 response 模块单元测试
- **THEN** SHALL 验证 success_response、error_response、paginated_response 函数的返回格式

#### Scenario: Exception classes tests
- **WHEN** 运行 exceptions 模块单元测试
- **THEN** SHALL 验证各异常类（AppException、AuthenticationException、NotFoundException 等）的属性和行为

### Requirement: Repository Layer Unit Tests
系统 SHALL 为 Repository 层提供单元测试，验证 CRUD 方法的 mock 调用逻辑。

#### Scenario: UserRepository tests
- **WHEN** 运行 UserRepository 单元测试
- **THEN** SHALL 验证 get_by_id、get_by_username、create、update 方法

#### Scenario: ArticleRepository tests
- **WHEN** 运行 ArticleRepository 单元测试
- **THEN** SHALL 验证 get_by_id、list_all、create、update、delete 方法

### Requirement: Test Naming Convention
所有测试 SHALL 遵循统一的命名约定：`test_<method>_<scenario>_<expected_result>`。

#### Scenario: Test method naming
- **WHEN** 开发者为 login 方法编写测试
- **THEN** 测试函数 SHALL 命名为如 `test_login_with_valid_credentials_returns_token` 或 `test_login_with_invalid_password_raises_auth_error`

### Requirement: Mock Isolation
单元测试 SHALL 使用 Mock 完全隔离外部依赖（数据库、Redis、文件系统），确保测试可独立运行。

#### Scenario: Database session mocked
- **WHEN** 运行任何 Service 单元测试
- **THEN** 数据库 Session SHALL 被 AsyncMock 替代，不触发真实数据库连接

#### Scenario: Redis mocked
- **WHEN** 运行 AuthService 单元测试
- **THEN** Redis 客户端 SHALL 被 Mock 替代，不触发真实 Redis 连接

### Requirement: Coverage Threshold
项目 SHALL 配置测试覆盖率阈值，确保核心代码的测试覆盖率达到预期。

#### Scenario: Coverage report generated
- **WHEN** 运行 `pytest --cov=app`
- **THEN** SHALL 生成覆盖率报告，显示各模块的行覆盖率

#### Scenario: Coverage threshold enforcement
- **WHEN** 配置覆盖率阈值为 80%
- **THEN** 如果总覆盖率低于 80%，测试 SHALL 报告警告或失败
