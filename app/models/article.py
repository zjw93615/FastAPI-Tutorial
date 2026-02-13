"""文章模型定义。

本模块定义了内容管理系统中的文章实体，作为业务功能的示例模型。
展示了如何实现：外键关联、枚举类型、多对一关系等 ORM 特性。

表结构说明：
    表名: articles
    主要字段:
        - title: 文章标题
        - content: 文章内容（支持 Markdown/HTML）
        - summary: 文章摘要
        - author_id: 作者ID（外键）
        - status: 发布状态（枚举类型）

关联关系：
    - author: 多对一关系，关联到 User 模型
    - 一篇文章只有一个作者，一个作者可以有多篇文章
"""

import enum

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

__all__ = ["Article", "ArticleStatus"]


class ArticleStatus(str, enum.Enum):
    """
    文章发布状态枚举。

    继承自 str 和 Enum，使得枚举值可以直接作为字符串使用，
    便于 JSON 序列化和数据库存储。

    Attributes:
        DRAFT: 草稿状态，文章未发布，仅作者可见
        PUBLISHED: 已发布状态，文章对外公开
        ARCHIVED: 已归档状态，文章从列表中隐藏但仍可通过直接链接访问
    """

    DRAFT = "draft"  # 草稿
    PUBLISHED = "published"  # 已发布
    ARCHIVED = "archived"  # 已归档


class Article(Base):
    """
    文章模型 - 内容管理系统的核心实体。

    文章是一个典型的业务实体示例，展示了 ORM 的常见用法：
    - 基本字段定义
    - 外键关联
    - 枚举类型
    - 关系映射

    Attributes:
        title: 文章标题，用于显示和搜索
        content: 文章正文内容，支持 Markdown 或 HTML 格式
        summary: 文章摘要，用于列表展示
        author_id: 作者的用户ID（外键）
        status: 文章发布状态
        author: 文章作者（User 实例）

    业务规则：
        - 文章创建时默认为草稿状态
        - 只有作者和超级管理员可以编辑/删除文章
        - 已发布的文章在列表中对所有人可见

    使用示例:
        # 创建文章
        article = Article(
            title="FastAPI 入门教程",
            content="# 简介\n...",
            summary="本文介绍如何使用 FastAPI 构建 Web API",
            author_id=current_user.id,
            status=ArticleStatus.DRAFT
        )

        # 发布文章
        article.status = ArticleStatus.PUBLISHED
    """

    __tablename__ = "articles"  # 数据库表名

    # ==================== 内容字段 ====================
    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        index=True,  # 索引优化标题搜索
        comment="文章标题",
    )

    content: Mapped[str] = mapped_column(
        Text,  # 使用 Text 类型支持长文本
        nullable=False,
        comment="文章内容（支持Markdown/HTML）",
    )

    summary: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,  # 摘要是可选的
        comment="文章摘要",
    )

    # ==================== 关联字段 ====================
    author_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),  # 外键关联到 users 表
        nullable=False,
        index=True,  # 索引优化按作者查询
        comment="作者ID",
    )

    # ==================== 状态字段 ====================
    status: Mapped[ArticleStatus] = mapped_column(
        Enum(ArticleStatus),  # 使用枚举类型
        default=ArticleStatus.DRAFT,  # 默认为草稿状态
        nullable=False,
        index=True,  # 索引优化状态筛选
        comment="发布状态",
    )

    # ==================== 关联关系 ====================
    # 文章与作者的多对一关系
    # lazy="selectin": 使用 selectin 策略预加载作者信息
    author: Mapped["User"] = relationship(  # noqa: F821
        "User",
        lazy="selectin",  # 加载策略
    )

    def __repr__(self) -> str:
        """
        返回文章实例的字符串表示。

        Returns:
            str: 包含 id、标题和状态的描述字符串
        """
        return f"<Article(id={self.id}, title='{self.title}', status='{self.status}')>"