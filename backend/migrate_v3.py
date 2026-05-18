from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


async def migrate_v3(conn: AsyncConnection):
    # 1. 创建 users 表
    await conn.execute(text("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) NOT NULL UNIQUE,
            hashed_password VARCHAR(200) NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """))

    # 2. 为业务表添加 user_id 列
    tables_to_update = [
        "wealth_snapshots",
        "asset_items",
        "monthly_income",
        "monthly_expense",
        "user_settings",
        "ai_conversations",
    ]

    for table in tables_to_update:
        try:
            await conn.execute(text(f"""
                ALTER TABLE {table} ADD COLUMN user_id INTEGER REFERENCES users(id)
            """""))
        except Exception:
            pass  # 列已存在，忽略

    # 3. 为 categories 表添加 user_id（分类按用户隔离）
    try:
        await conn.execute(text("""
            ALTER TABLE categories ADD COLUMN user_id INTEGER REFERENCES users(id)
        """))
    except Exception:
        pass

    # 4. 创建默认用户（如果存在历史数据）
    result = await conn.execute(text("SELECT COUNT(*) FROM users"))
    count = result.scalar()
    if count == 0:
        # 检查是否有历史数据需要迁移
        result = await conn.execute(text("SELECT COUNT(*) FROM wealth_snapshots"))
        has_data = result.scalar() > 0

        if has_data:
            # 创建默认用户并关联历史数据
            from backend.auth import hash_password
            hashed = hash_password("admin")
            await conn.execute(text("""
                INSERT INTO users (id, username, hashed_password) VALUES (1, 'admin', :pw)
            """), {"pw": hashed})

            # 将历史数据关联到默认用户
            for table in tables_to_update:
                try:
                    await conn.execute(text(f"""
                        UPDATE {table} SET user_id = 1 WHERE user_id IS NULL
                    """))
                except Exception:
                    pass

            try:
                await conn.execute(text("""
                    UPDATE categories SET user_id = 1 WHERE user_id IS NULL
                """))
            except Exception:
                pass
