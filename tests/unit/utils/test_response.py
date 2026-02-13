"""
响应工具模块单元测试。

测试内容：
- success_response: 成功响应构建
- error_response: 错误响应构建
- paginated_response: 分页响应构建
"""

from unittest.mock import patch

import pytest

from app.utils.response import (
    success_response,
    error_response,
    paginated_response,
)
from app.utils.error_codes import ErrorCode


class TestSuccessResponse:
    """成功响应测试。"""

    def test_success_response_with_data(self):
        """测试带数据的成功响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            data = {"id": 1, "name": "Test"}
            response = success_response(data=data)
            
            assert response["code"] == ErrorCode.SUCCESS
            assert response["message"] == "操作成功"
            assert response["data"] == data
            assert response["request_id"] == "test-req-id"

    def test_success_response_without_data(self):
        """测试无数据的成功响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            response = success_response()
            
            assert response["code"] == ErrorCode.SUCCESS
            assert response["message"] == "操作成功"
            assert response["data"] is None

    def test_success_response_with_custom_message(self):
        """测试自定义消息的成功响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            custom_msg = "创建成功"
            response = success_response(message=custom_msg)
            
            assert response["message"] == custom_msg

    def test_success_response_with_custom_code(self):
        """测试自定义业务码的成功响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            custom_code = 1000
            response = success_response(code=custom_code)
            
            assert response["code"] == custom_code

    def test_success_response_with_list_data(self):
        """测试列表数据的成功响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            data = [{"id": 1}, {"id": 2}]
            response = success_response(data=data)
            
            assert response["data"] == data
            assert len(response["data"]) == 2


class TestErrorResponse:
    """错误响应测试。"""

    def test_error_response_basic(self):
        """测试基本错误响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            response = error_response(
                message="用户不存在",
                code=ErrorCode.USER_NOT_FOUND,
            )
            
            assert response["code"] == ErrorCode.USER_NOT_FOUND
            assert response["message"] == "用户不存在"
            assert response["data"] is None
            assert response["request_id"] == "test-req-id"

    def test_error_response_with_details(self):
        """测试带详情的错误响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            details = {"field": "username", "error": "必填"}
            response = error_response(
                message="验证失败",
                code=ErrorCode.VALIDATION_ERROR,
                details=details,
            )
            
            assert response["details"] == details

    def test_error_response_without_details(self):
        """测试无详情的错误响应不包含 details 字段。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            response = error_response(
                message="服务器错误",
                code=ErrorCode.INTERNAL_SERVER_ERROR,
            )
            
            assert "details" not in response


class TestPaginatedResponse:
    """分页响应测试。"""

    def test_paginated_response_basic(self):
        """测试基本分页响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            items = [{"id": 1}, {"id": 2}]
            response = paginated_response(
                items=items,
                total=100,
                page=1,
                page_size=20,
            )
            
            assert response["code"] == ErrorCode.SUCCESS
            assert response["message"] == "操作成功"
            assert response["data"]["items"] == items
            
            pagination = response["data"]["pagination"]
            assert pagination["page"] == 1
            assert pagination["page_size"] == 20
            assert pagination["total"] == 100
            assert pagination["total_pages"] == 5
            assert pagination["has_next"] is True
            assert pagination["has_prev"] is False

    def test_paginated_response_last_page(self):
        """测试最后一页的分页响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            items = [{"id": 1}]
            response = paginated_response(
                items=items,
                total=100,
                page=5,
                page_size=20,
            )
            
            pagination = response["data"]["pagination"]
            assert pagination["has_next"] is False
            assert pagination["has_prev"] is True

    def test_paginated_response_middle_page(self):
        """测试中间页的分页响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            items = [{"id": 1}]
            response = paginated_response(
                items=items,
                total=100,
                page=3,
                page_size=20,
            )
            
            pagination = response["data"]["pagination"]
            assert pagination["has_next"] is True
            assert pagination["has_prev"] is True

    def test_paginated_response_single_page(self):
        """测试只有一页的分页响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            items = [{"id": 1}]
            response = paginated_response(
                items=items,
                total=5,
                page=1,
                page_size=20,
            )
            
            pagination = response["data"]["pagination"]
            assert pagination["total_pages"] == 1
            assert pagination["has_next"] is False
            assert pagination["has_prev"] is False

    def test_paginated_response_empty_items(self):
        """测试空数据的分页响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            response = paginated_response(
                items=[],
                total=0,
                page=1,
                page_size=20,
            )
            
            assert response["data"]["items"] == []
            pagination = response["data"]["pagination"]
            assert pagination["total"] == 0
            assert pagination["total_pages"] == 0

    def test_paginated_response_custom_message(self):
        """测试自定义消息的分页响应。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            response = paginated_response(
                items=[],
                total=0,
                page=1,
                page_size=20,
                message="查询完成",
            )
            
            assert response["message"] == "查询完成"

    def test_paginated_response_total_pages_calculation(self):
        """测试总页数计算的边界情况。"""
        with patch("app.utils.response.get_request_id", return_value="test-req-id"):
            # 21 条记录，每页 20 条，应该是 2 页
            response = paginated_response(
                items=[],
                total=21,
                page=1,
                page_size=20,
            )
            
            pagination = response["data"]["pagination"]
            assert pagination["total_pages"] == 2
