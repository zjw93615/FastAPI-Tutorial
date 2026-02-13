"""
角色模型和关联表定义。

本模块定义了 RBAC（基于角色的访问控制）系统中的角色实体，以及用户与角色的多对多关联表。

RBAC 架构说明：
    用户 (User) -- 多对多 --> 角色 (Role) -- 多对多 --> 权限 (Permission)

    用户通过角色获得权限，一个用户可以有多个角色，一个角色可以有多个权限。
    这种设计使得权限管理更加灵活，可以轻松地为一组用户分配相同的权限集。

表结构说明：
    主表 - roles:
        - name: 角色标识符（如 'super_admin'、'user'）
        - display_name: 显示名称
        - description: 角色描述
        - is_builtin: 是否为内置角色

    关联表 - user_roles:
        - user_id: 用户ID（外键）
        - role_id: 角色ID（外键）
        - 复合主键确保用户-角色关系唯一
"""

from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

__all__ = ["Role", "user_roles"]


# ==================== 用户-角色关联表 ====================
# 多对多关系的中间表，不需要额外的属性字段，因此使用 Table 而非模型类
user_roles = Table(
    "user_roles",  # 表名
    Base.metadata,  # 元数据，用于 Alembic 迁移检测
    Column(
        "user_id",
        Integer,
        ForeignKey("users.id"),  # 外键关联到 users 表
        primary_key=True,  # 复合主键的一部分
    ),
    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id"),  # 外键关联到 roles 表
        primary_key=True,  # 复合主键的一部分
    ),
)


class Role(Base):
    """
    角色模型 - RBAC 系统的核心实体。

    角色是连接用户和权限的桥梁，实现了权限的分组管理。
    系统预置了一些内置角色（如 super_admin），这些角色不能被删除或修改。

    Attributes:
        name: 角色标识符，用于代码中的权限检查（如 'super_admin'）
        display_name: 角色显示名称，用于 UI 展示
        description: 角色的详细描述
        is_builtin: 是否为系统内置角色，内置角色不可删除
        users: 拥有此角色的用户列表（多对多关系）
        permissions: 此角色拥有的权限列表（多对多关系）

    预置角色：
        - super_admin: 超级管理员，拥有所有权限
        - user: 普通用户，拥有基本权限

    使用示例:
        # 创建角色
        admin_role = Role(
            name="admin",
            display_name="管理员",
            description="系统管理员角色"
        )

        # 检查用户角色
        if any(role.name == "super_admin" for role in user.roles):
            print("用户是超级管理员")
    """

    __tablename__ = "roles"  # 数据库表名

    # ==================== 基本信息字段 ====================
    name: Mapped[str] = mapped_column(
        String(50),
        unique=True,  # 角色名称必须唯一
        nullable=False,
        index=True,  # 索引优化查询
        comment="角色标识符（唯一）",
    )

    display_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="角色显示名称",
    )

    description: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,  # 描述是可选的
        comment="角色描述",
    )

    # ==================== 系统标识字段 ====================
    is_builtin: Mapped[bool] = mapped_column(
        Boolean,
        default=False,  # 默认非内置
        nullable=False,
        comment="是否为系统内置角色（内置角色不可删除）",
    )

    # ==================== 关联关系 ====================
    # 角色与用户的多对多关系（反向引用）
    users: Mapped[list["User"]] = relationship(  # noqa: F821
        "User",
        secondary="user_roles",  # 中间表
        back_populates="roles",  # User 模型中的反向引用
        lazy="selectin",  # 加载策略
    )

    # 角色与权限的多对多关系
    permissions: Mapped[list["Permission"]] = relationship(  # noqa: F821
        "Permission",
        secondary="role_permissions",  # 中间表
        back_populates="roles",  # Permission 模型中的反向引用
        lazy="selectin",  # 加载策略
    )

    def __repr__(self) -> str:
        """
        返回角色实例的字符串表示。

        Returns:
            str: 包含 id、名称和显示名称的描述字符串
        """
        return f"<Role(id={self.id}, name='{self.name}', display_name='{self.display_name}')>"