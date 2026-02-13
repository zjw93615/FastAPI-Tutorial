"""通用基础仓库类 - 数据库操作的抽象层。

本模块实现了 Repository Pattern（仓库模式），提供了通用的 CRUD 操作封装。
仓库模式的优势：
1. 将数据访问逻辑与业务逻辑分离
2. 提供统一的数据访问接口
3. 便于单元测试（可以轻松模拟仓库）
4. 集中管理查询逻辑，避免重复代码

设计说明：
    - 使用 Python 泛型实现，可用于任何继承 Base 的模型
    - 自动处理软删除逻辑（is_deleted=False 过滤）
    - 所有查询都是异步的，适配 SQLAlchemy 2.0 异步引擎
    - 不直接 commit 事务，由调用层控制事务边界

使用示例：
    class UserRepository(BaseRepository[User]):
        def __init__(self, session: AsyncSession):
            super().__init__(User, session)

        async def get_by_username(self, username: str) -> User | None:
            # 自定义查询方法
            ...
"""

from typing import Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import Base

# 定义泛型类型变量，限定为 Base 的子类
ModelType = TypeVar("ModelType", bound=Base)

__all__ = ["BaseRepository"]


class BaseRepository(Generic[ModelType]):
    """
    通用仓库基类 - 提供标准 CRUD 操作。

    这是一个泛型类，可以用于任何继承自 Base 的 ORM 模型。
    所有查询默认排除软删除的记录（is_deleted=False）。

    Attributes:
        model: ORM 模型类
        session: SQLAlchemy 异步会话

    泛型参数:
        ModelType: 继承自 Base 的 ORM 模型类型

    使用示例:
        # 创建特定模型的仓库
        class ArticleRepository(BaseRepository[Article]):
            def __init__(self, session: AsyncSession):
                super().__init__(Article, session)

        # 使用仓库
        repo = ArticleRepository(session)
        article = await repo.get_by_id(1)
        articles, total = await repo.get_list(page=1, page_size=10)
    """

    def __init__(self, model: type[ModelType], session: AsyncSession):
        """
        初始化仓库实例。

        Args:
            model: SQLAlchemy ORM 模型类
            session: 异步数据库会话，由依赖注入提供
        """
        self.model = model  # ORM 模型类
        self.session = session  # 数据库会话

    async def get_by_id(self, id: int) -> ModelType | None:
        """
        根据 ID 获取单条记录。

        自动排除软删除的记录。

        Args:
            id: 记录的主键 ID

        Returns:
            ModelType | None: 找到返回模型实例，未找到返回 None
        """
        stmt = select(self.model).where(
            self.model.id == id,
            self.model.is_deleted == False  # noqa: E712 SQLAlchemy 需要 == False
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_list(
        self, page: int = 1, page_size: int = 20, filters: list | None = None
    ) -> tuple[list[ModelType], int]:
        """
        获取分页列表。

        支持自定义过滤条件，默认按 ID 降序排序（最新的在前面）。

        Args:
            page: 页码，从 1 开始
            page_size: 每页记录数
            filters: 额外的 SQLAlchemy 过滤条件列表

        Returns:
            tuple[list[ModelType], int]: 包含两个元素的元组：
                - 当前页的记录列表
                - 符合条件的总记录数（用于分页计算）

        示例:
            # 获取第一页，每页10条
            items, total = await repo.get_list(page=1, page_size=10)

            # 带过滤条件
            items, total = await repo.get_list(
                page=1,
                page_size=10,
                filters=[Article.status == ArticleStatus.PUBLISHED]
            )
        """
        if filters is None:
            filters = []

        # 基础过滤条件：排除软删除的记录
        base_filters = [self.model.is_deleted == False]  # noqa: E712
        all_filters = base_filters + filters

        # 统计符合条件的总记录数
        count_stmt = select(func.count()).select_from(self.model).where(*all_filters)
        total_result = await self.session.execute(count_stmt)
        total = total_result.scalar() or 0

        # 计算偏移量并获取当前页数据
        offset = (page - 1) * page_size
        stmt = (
            select(self.model)
            .where(*all_filters)
            .offset(offset)
            .limit(page_size)
            .order_by(self.model.id.desc())  # 按 ID 降序排序
        )
        result = await self.session.execute(stmt)
        items = result.scalars().all()

        return list(items), total

    async def create(self, **kwargs) -> ModelType:
        """
        创建新记录。

        将模型实例添加到会话并刷新，但不提交事务。
        事务的提交由调用层（通常是服务层或依赖注入）控制。

        Args:
            **kwargs: 模型的字段值，作为关键字参数传入

        Returns:
            ModelType: 创建的模型实例（已包含数据库生成的 ID 等字段）

        示例:
            user = await repo.create(
                username="john",
                email="john@example.com",
                hashed_password="..."
            )
        """
        instance = self.model(**kwargs)  # 创建模型实例
        self.session.add(instance)  # 添加到会话
        await self.session.flush()  # 刷新以获取数据库生成的值（如自增ID）
        await self.session.refresh(instance)  # 刷新实例以加载所有字段
        return instance

    async def update(self, instance: ModelType, **kwargs) -> ModelType:
        """
        更新现有记录。

        只更新传入的字段，其他字段保持不变。
        updated_at 会自动更新（由 ORM 模型定义）。

        Args:
            instance: 要更新的模型实例
            **kwargs: 要更新的字段值

        Returns:
            ModelType: 更新后的模型实例

        示例:
            user = await repo.get_by_id(1)
            updated_user = await repo.update(user, email="new@example.com")
        """
        for key, value in kwargs.items():
            if hasattr(instance, key):  # 只更新存在的属性
                setattr(instance, key, value)

        await self.session.flush()  # 刷新以触发 onupdate
        await self.session.refresh(instance)  # 刷新实例以获取最新值
        return instance

    async def soft_delete(self, instance: ModelType) -> None:
        """
        软删除记录。

        不从数据库物理删除数据，而是设置 is_deleted=True。
        软删除的记录在后续查询中会被自动过滤。

        Args:
            instance: 要删除的模型实例

        注意:
            软删除是不可逆的（在当前实现中），如需恢复请直接操作数据库。
        """
        instance.is_deleted = True
        await self.session.flush()