"""
用户模型定义。

本模块定义了系统用户的 ORM 模型，是认证和授权系统的核心实体。

表结构说明：
    表名: users
    主要字段:
        - username: 用户名（唯一，用于登录）
        - email: 邮箱地址（唯一）
        - hashed_password: 加密后的密码
        - is_active: 账户状态
        - avatar: 头像 URL

关联关系：
    - roles: 多对多关系，通过 user_roles 中间表关联 Role 模型
    - 用户可以拥有多个角色，角色决定用户的权限

安全说明：
    - 密码以 Bcrypt 哈希形式存储，永不存储明文密码
    - is_active 可用于禁用账户而不删除数据
"""

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

__all__ = ["User"]


class User(Base):
    """
    用户模型 - 系统用户实体。

    用户是系统的核心实体，承载认证信息和权限关联。
    通过 RBAC（基于角色的访问控制）模式，用户的权限由其关联的角色决定。

    Attributes:
        username: 用户名，用于登录，必须唯一
        email: 电子邮箱，必须唯一
        hashed_password: Bcrypt 哈希密码
        is_active: 账户激活状态，False 表示账户被禁用
        avatar: 用户头像 URL（可选）
        roles: 用户关联的角色列表（多对多关系）

    表关联:
        - user_roles: 用户-角色关联表（多对多）

    使用示例:
        # 创建用户
        user = User(
            username="john",
            email="john@example.com",
            hashed_password=hash_password("secret123")
        )

        # 访问用户角色
        for role in user.roles:
            print(role.name)
    """

    __tablename__ = "users"  # 数据库表名

    # ==================== 认证相关字段 ====================
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,  # 唯一约束
        nullable=False,
        index=True,  # 添加索引以优化登录查询
        comment="用户名（唯一，用于登录）",
    )

    email: Mapped[str] = mapped_column(
        String(100),
        unique=True,  # 唯一约束
        nullable=False,
        index=True,  # 添加索引以优化邮箱查询
        comment="电子邮箱（唯一）",
    )

    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Bcrypt 哈希密码",
    )

    # ==================== 账户状态字段 ====================
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,  # 默认激活
        nullable=False,
        comment="账户激活状态（False表示已禁用）",
    )

    # ==================== 用户资料字段 ====================
    avatar: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,  # 可选字段
        comment="用户头像URL",
    )

    # ==================== 关联关系 ====================
    # 用户与角色的多对多关系
    # secondary: 指定中间表名
    # back_populates: 双向关系的反向引用
    # lazy="selectin": 使用 selectin 加载策略，减少 N+1 查询问题
    roles: Mapped[list["Role"]] = relationship(  # noqa: F821
        "Role",
        secondary="user_roles",  # 中间表
        back_populates="users",  # Role 模型中的反向引用属性
        lazy="selectin",  # 加载策略
    )

    def __repr__(self) -> str:
        """
        返回用户实例的字符串表示。

        Returns:
            str: 包含 id、用户名和邮箱的描述字符串
        """
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"