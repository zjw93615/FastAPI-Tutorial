## Context

当前项目是一个企业级 FastAPI 应用，采用分层架构（Routes → Services → Repositories）。测试目录 `tests/` 已存在但为空，缺乏实际的测试用例。项目使用 SQLAlchemy async、Redis 缓存、JWT 认证等技术栈。

## Goals / Non-Goals

**Goals:**
- 建立完整的单元测试基础设施（fixtures、mocks、配置）
- 覆盖 Services 层所有业务逻辑（核心测试对象）
- 覆盖 Utils 工具函数（security、response、exceptions）
- 覆盖 Repositories 层数据访问逻辑
- 测试覆盖率目标 ≥ 80%

**Non-Goals:**
- 集成测试（需要真实数据库/Redis 连接）
- E2E 端到端测试
- Routes 层测试（属于集成测试范畴）
- 性能测试

## Decisions

### 1. 测试框架选择：pytest + pytest-asyncio
**决策**：使用 pytest 作为测试框架，配合 pytest-asyncio 支持异步测试。
**替代方案**：unittest（标准库但语法繁琐）、nose2（社区活跃度低）
**理由**：pytest 是 Python 生态最流行的测试框架，语法简洁，插件丰富，与 FastAPI 生态兼容性最佳。

### 2. Mock 策略：依赖注入 + unittest.mock
**决策**：利用现有的依赖注入设计，使用 `unittest.mock.AsyncMock` 模拟数据库 Session 和 Redis 连接。
**理由**：Services 已设计为接收 session 参数，天然支持 mock 注入，无需重构代码。

### 3. 测试文件组织结构
**决策**：测试文件按被测模块组织：
```
tests/
├── conftest.py          # 全局 fixtures
├── unit/
│   ├── conftest.py      # 单元测试专用 fixtures
│   ├── services/
│   │   ├── test_auth_service.py
│   │   ├── test_user_service.py
│   │   └── ...
│   ├── utils/
│   │   ├── test_security.py
│   │   └── test_response.py
│   └── repositories/
│       └── test_*.py
```

### 4. 覆盖率工具：pytest-cov
**决策**：使用 pytest-cov 生成测试覆盖率报告，配置最低覆盖率阈值。
**配置**：在 `pytest.ini` 中添加覆盖率配置。

## Risks / Trade-offs

- **风险**：Mock 过度可能导致测试与实际行为脱节 → 缓解：确保 Mock 行为与真实实现一致，定期进行集成测试验证
- **风险**：异步测试可能出现事件循环问题 → 缓解：统一使用 `pytest-asyncio` 的 `asyncio_mode = auto` 配置
- **权衡**：单元测试无法覆盖数据库查询正确性 → 接受：这是集成测试的职责，单元测试聚焦业务逻辑
