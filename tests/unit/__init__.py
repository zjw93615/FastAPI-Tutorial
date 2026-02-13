"""
单元测试包。

单元测试用于测试单个函数、方法或类的行为，不依赖外部服务。

测试原则:
    1. 每个测试只测试一个功能点
    2. 使用 Mock 隔离外部依赖
    3. 测试应该快速且可重复运行
    4. 测试名称应清晰描述测试内容

常用工具:
    - pytest: 测试框架
    - pytest-mock: Mock 工具
    - pytest-asyncio: 异步测试支持

示例:
    def test_hash_password():
        password = "test123"
        hashed = hash_password(password)
        assert verify_password(password, hashed)
"""
