## Why

项目当前缺乏系统性的单元测试覆盖，导致代码变更时无法快速验证功能正确性，也无法保证代码质量。为了支持持续集成和重构信心，需要建立完整的单元测试体系，确保核心业务逻辑（Services）、工具函数（Utils）和数据访问层（Repositories）的测试覆盖。

## What Changes

- 新增 `pytest` 测试基础设施配置（conftest.py、fixtures）
- 新增 Services 层单元测试（AuthService、UserService、ArticleService、RoleService、PermissionService）
- 新增 Utils 工具函数单元测试（security、response、exceptions）
- 新增 Repositories 层单元测试
- 配置测试覆盖率报告（pytest-cov）

## Capabilities

### New Capabilities
- `unit-testing`: 定义项目单元测试标准、结构、命名约定和覆盖率要求

### Modified Capabilities
<!-- 无需修改现有规范，测试是对现有功能的验证而非行为变更 -->

## Impact

- 新增文件：`tests/conftest.py`、`tests/unit/test_*.py` 系列文件
- 依赖更新：需确保 `pytest`, `pytest-asyncio`, `pytest-mock`, `pytest-cov` 已在 `requirements.txt`
- CI/CD：测试可集成到持续集成流程
