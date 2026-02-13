"""
集成测试包。

集成测试用于测试多个组件协同工作的行为，包括数据库操作和 API 端点。

测试原则:
    1. 测试完整的请求-响应流程
    2. 使用真实的测试数据库
    3. 每个测试后清理测试数据
    4. 测试 API 的边界情况和错误处理

测试 Fixtures:
    - client: TestClient 实例
    - db_session: 测试数据库会话
    - auth_headers: 认证请求头

示例:
    async def test_login(client, db_session):
        response = await client.post("/auth/login", json={
            "username": "admin",
            "password": "admin123"
        })
        assert response.status_code == 200
        assert "access_token" in response.json()
"""
