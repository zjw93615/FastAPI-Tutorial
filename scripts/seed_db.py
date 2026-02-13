"""
数据库初始化种子数据脚本。

本脚本用于初始化系统所需的基础数据，包括权限、角色和管理员用户。
通常在首次部署或重置数据库后运行。

运行方式:
    python scripts/seed_db.py

创建的数据:
    1. 权限 (Permissions):
       - user:create/read/update/delete/assign_role
       - role:create/read/update/delete/assign_permission
       - permission:create/read/update/delete
       - article:create/read/update/delete

    2. 角色 (Roles):
       - super_admin: 超级管理员（拥有所有权限）
       - user: 普通用户（基础权限）

    3. 用户 (Users):
       - admin / admin123（超级管理员账号）

注意:
    - 脚本具有幂等性，重复运行不会创建重复数据
    - 生产环境请及时修改 admin 用户密码
"""

import asyncio
import sys
from pathlib import Path

# 将项目根目录添加到 Python 路径，确保可以导入 app 模块
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import select

from app.db.session import async_session_maker
from app.models.permission import Permission
from app.models.role import Role
from app.models.user import User
from app.utils.logging import logger
from app.utils.security import hash_password


async def seed_permissions():
    """
    创建初始权限数据。

    按照 "资源:操作" 的格式创建所有系统权限。
    如果权限已存在则跳过。
    """
    permissions_data = [
        # User permissions - 用户管理相关权限
        {"code": "user:create", "display_name": "创建用户", "description": "允许创建新用户"},
        {"code": "user:read", "display_name": "查看用户", "description": "允许查看用户信息"},
        {"code": "user:update", "display_name": "更新用户", "description": "允许更新用户信息"},
        {"code": "user:delete", "display_name": "删除用户", "description": "允许删除用户"},
        {"code": "user:assign_role", "display_name": "分配角色", "description": "允许为用户分配角色"},
        # Role permissions - 角色管理相关权限
        {"code": "role:create", "display_name": "创建角色", "description": "允许创建新角色"},
        {"code": "role:read", "display_name": "查看角色", "description": "允许查看角色信息"},
        {"code": "role:update", "display_name": "更新角色", "description": "允许更新角色信息"},
        {"code": "role:delete", "display_name": "删除角色", "description": "允许删除角色"},
        {"code": "role:assign_permission", "display_name": "分配权限", "description": "允许为角色分配权限"},
        # Permission permissions - 权限管理相关权限
        {"code": "permission:create", "display_name": "创建权限", "description": "允许创建新权限"},
        {"code": "permission:read", "display_name": "查看权限", "description": "允许查看权限信息"},
        {"code": "permission:update", "display_name": "更新权限", "description": "允许更新权限信息"},
        {"code": "permission:delete", "display_name": "删除权限", "description": "允许删除权限"},
        # Article permissions - 文章管理相关权限
        {"code": "article:create", "display_name": "创建文章", "description": "允许创建新文章"},
        {"code": "article:read", "display_name": "查看文章", "description": "允许查看文章"},
        {"code": "article:update", "display_name": "更新文章", "description": "允许更新文章"},
        {"code": "article:delete", "display_name": "删除文章", "description": "允许删除文章"},
    ]

    async with async_session_maker() as session:
        for perm_data in permissions_data:
            code = perm_data["code"]
            result = await session.execute(select(Permission).where(Permission.code == code))
            existing = result.scalar_one_or_none()

            if not existing:
                permission = Permission(**perm_data)
                session.add(permission)
                logger.info(f"Created permission: {code}")

        await session.commit()
        logger.info("✅ Permissions seeded successfully")


async def seed_roles():
    """
    创建初始角色并分配权限。

    创建的角色:
        - super_admin: 超级管理员，拥有所有权限
        - user: 普通用户，拥有文章管理和用户查看权限
    """
    async with async_session_maker() as session:
        # 获取所有权限
        result = await session.execute(select(Permission))
        all_permissions = result.scalars().all()

        # Create super_admin role with all permissions
        result = await session.execute(select(Role).where(Role.name == "super_admin"))
        super_admin = result.scalar_one_or_none()

        if not super_admin:
            super_admin = Role(
                name="super_admin",
                display_name="超级管理员",
                description="拥有系统所有权限的超级管理员",
                is_builtin=True,
            )
            super_admin.permissions = list(all_permissions)
            session.add(super_admin)
            logger.info("Created role: super_admin")

        # Create regular user role with limited permissions
        result = await session.execute(select(Role).where(Role.name == "user"))
        user_role = result.scalar_one_or_none()

        if not user_role:
            # User role can read users and manage their own articles
            user_permissions = [
                p
                for p in all_permissions
                if p.code in ["user:read", "article:create", "article:read", "article:update", "article:delete"]
            ]
            user_role = Role(
                name="user",
                display_name="普通用户",
                description="具有基础权限的普通用户",
                is_builtin=True,
            )
            user_role.permissions = user_permissions
            session.add(user_role)
            logger.info("Created role: user")

        await session.commit()
        logger.info("✅ Roles seeded successfully")


async def seed_users():
    """
    创建初始管理员用户。

    创建的用户:
        - 用户名: admin
        - 密码: admin123
        - 角色: super_admin

    警告:
        生产环境部署后请立即修改默认密码！
    """
    async with async_session_maker() as session:
        # 检查 admin 用户是否已存在
        result = await session.execute(select(User).where(User.username == "admin"))
        admin = result.scalar_one_or_none()

        if not admin:
            # Get super_admin role
            result = await session.execute(select(Role).where(Role.name == "super_admin"))
            super_admin_role = result.scalar_one()

            # Create admin user
            admin = User(
                username="admin",
                email="admin@example.com",
                hashed_password=hash_password("admin123"),
                is_active=True,
            )
            admin.roles = [super_admin_role]
            session.add(admin)
            await session.commit()
            logger.info("Created admin user: admin / admin123")
            logger.info("✅ Users seeded successfully")
        else:
            logger.info("Admin user already exists, skipping")


async def seed_all():
    """
    运行所有种子数据函数。

    执行顺序:
        1. seed_permissions() - 创建权限
        2. seed_roles() - 创建角色并关联权限
        3. seed_users() - 创建管理员用户
    """
    logger.info("🌱 Starting database seeding...")

    await seed_permissions()
    await seed_roles()
    await seed_users()

    logger.info("🎉 Database seeding complete!")


if __name__ == "__main__":
    asyncio.run(seed_all())
