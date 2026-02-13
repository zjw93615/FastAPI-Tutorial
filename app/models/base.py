"""SQLAlchemy 声明式基类和通用模型混入类。

本模块定义了所有 ORM 模型的基类，提供了通用的字段和行为：
1. 自增主键 (id)
2. 时间戳字段 (created_at, updated_at)
3. 软删除标识 (is_deleted)

设计说明：
    - 所有业务模型都应继承自 Base 类
    - 软删除模式：记录不会真正从数据库中删除，而是设置 is_deleted=True
    - 时间戳自动维护：created_at 在创建时设置，updated_at 在每次更新时自动更新

使用示例：
    from app.models.base import Base

    class MyModel(Base):
        __tablename__ = "my_table"
        name: Mapped[str] = mapped_column(String(100))
"""

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

__all__ = ["Base"]


class Base(DeclarativeBase):
    """
    SQLAlchemy 声明式基类。

    所有 ORM 模型的基类，提供以下通用字段：
    - id: 自增整数主键
    - created_at: 创建时间戳
    - updated_at: 更新时间戳（每次修改自动更新）
    - is_deleted: 软删除标识

    继承此类的模型将自动拥有这些字段，无需重复定义。

    注意事项：
        - 子类必须定义 __tablename__ 属性指定表名
        - 软删除的记录仍然存在于数据库中，查询时需要注意过滤
        - 时间戳使用 UTC 时间
    """

    # ==================== 主键字段 ====================
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,  # 设置为主键
        autoincrement=True,  # 自动递增
        comment="主键ID",
    )

    # ==================== 时间戳字段 ====================
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,  # 创建时自动设置为当前 UTC 时间
        nullable=False,
        comment="创建时间",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,  # 创建时设置初始值
        onupdate=datetime.utcnow,  # 更新时自动更新为当前时间
        nullable=False,
        comment="更新时间",
    )

    # ==================== 软删除标识 ====================
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        default=False,  # 默认未删除
        nullable=False,
        index=True,  # 添加索引以优化软删除查询
        comment="软删除标识（True表示已删除）",
    )

    def __repr__(self) -> str:
        """
        返回模型实例的字符串表示。

        格式: <类名(id=主键值)>

        Returns:
            str: 模型的可读字符串表示
        """
        return f"<{self.__class__.__name__}(id={self.id})>"