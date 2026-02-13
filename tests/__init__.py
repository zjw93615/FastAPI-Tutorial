"""
测试模块包。

本包包含项目的所有测试用例。

测试结构:
    tests/
    ├── unit/           # 单元测试（测试单个函数/类）
    │   └── ...
    └── integration/    # 集成测试（测试多个组件协作）
        └── ...

运行测试:
    # 运行所有测试
    pytest

    # 运行单元测试
    pytest tests/unit

    # 运行集成测试
    pytest tests/integration

    # 显示覆盖率报告
    pytest --cov=app --cov-report=html

测试配置:
    配置文件: pytest.ini 或 pyproject.toml
    测试数据库: 使用独立的测试数据库，避免影响开发数据
"""
