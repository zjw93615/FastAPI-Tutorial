"""
权限模型和关联表定义。

本模块定义了 RBAC 系统中的权限实体，以及角色与权限的多对多关联表。

权限设计说明：
    权限采用 "资源:操作" 的命名格式（如 'article:create'、'user:delete'）
    这种格式便于理解和管理，也方便在代码中进行权限检查。

    常见的操作类型：
        - create: 创建资源
        - read: 读取资源
        - update: 更新资源
        - delete: 删除资源
        - 其他自定义操作: 如 user:assign_role

表结构说明：
    主表 - permissions:
        - code: 权限代码（如 'article:create'）
        - display_name: 显示名称
        - description: 权限描述

    关联表 - role_permissions:
        - role_id: 角色ID（外键）
        - permission_id: 权限ID（外键）
        - 复合主键确保角色-权限关系唯一
"""

from sqlalchemy import Column, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

__all__ = ["Permission", "role_permissions"]


# ==================== 角色-权限关联表 ====================
# 多对多关系的中间表，用于连接 Role 和 Permission
role_permissions = Table(
    "role_permissions",  # 表名
    Base.metadata,  # 元数据，用于 Alembic 迁移检测
    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id"),  # 外键关联到 roles 表
        primary_key=True,  # 复合主键的一部分
    ),
    Column(
        "permission_id",
        Integer,
        ForeignKey("permissions.id"),  # 外键关联到 permissions 表
        primary_key=True,  # 复合主键的一部分
    ),
)


class Permission(Base):
    """
    权限模型 - 细粒度访问控制的基本单元。

    权限代表系统中的一个具体操作能力，通过角色分配给用户。
    权限使用 "资源:操作" 格式的代码来标识，便于程序化的权限检查。

    Attributes:
        code: 权限代码，格式为 "资源:操作"（如 'article:create'）
        display_name: 权限的显示名称，用于 UI 展示
        description: 权限的详细描述
        roles: 拥有此权限的角色列表（多对多关系）

    权限代码示例：
        - user:create - 创建用户
        - user:read - 查看用户
        - user:update - 更新用户
        - user:delete - 删除用户
        - user:assign_role - 为用户分配角色
        - article:create - 创建文章
        - role:assign_permission - 为角色分配权限

    使用示例:
        # 创建权限
        perm = Permission(
            code="article:publish",
            display_name="发布文章",
            description="允许发布文章到公开状态"
        )

        # 检查用户权限
        def has_permission(user: User, code: str) -> bool:
            for role in user.roles:
                for perm in role.permissions:
                    if perm.code == code:
                        return True
            return False
    """

    __tablename__ = "permissions"  # 数据库表名

    # ==================== 基本信息字段 ====================
    code: Mapped[str] = mapped_column(
        String(100),
        unique=True,  # 权限代码必须唯一
        nullable=False,
        index=True,  # 索引优化权限查询
        comment="权限代码（格式：资源:操作）",
    )

    display_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="权限显示名称",
    )

    description: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,  # 描述是可选的
        comment="权限描述",
    )

    # ==================== 关联关系 ====================
    # 权限与角色的多对多关系（反向引用）
    roles: Mapped[list["Role"]] = relationship(  # noqa: F821
        "Role",
        secondary="role_permissions",  # 中间表
        back_populates="permissions",  # Role 模型中的反向引用
        lazy="selectin",  # 加载策略
    )

    def __repr__(self) -> str:
        """
        返回权限实例的字符串表示。

        Returns:
            str: 包含 id 和权限代码的描述字符串
        """
        return f"<Permission(id={self.id}, code='{self.code}')>"