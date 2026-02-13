"""
应用程序入口点模块。

本模块是整个 FastAPI 应用的启动入口，负责：
1. 调用应用工厂函数创建 FastAPI 实例
2. 配置 Uvicorn ASGI 服务器参数
3. 启动开发服务器（支持热重载）

启动方式：
    开发模式: python main.py
    生产模式: gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
"""

import uvicorn

from app.factory import create_app

# 通过工厂函数创建 FastAPI 应用实例
# 这是一个全局变量，供 Uvicorn/Gunicorn 等 ASGI 服务器使用
app = create_app()

if __name__ == "__main__":
    # 开发环境下直接运行此脚本启动服务器
    uvicorn.run(
        "main:app",  # 应用导入路径，格式为 "模块名:应用变量名"
        host="0.0.0.0",  # 监听所有网络接口
        port=8000,  # 服务端口号
        reload=True,  # 启用热重载，代码变更时自动重启（仅开发环境使用）
        log_config=None,  # 禁用 Uvicorn 默认日志配置，使用自定义的 Loguru 配置
    )