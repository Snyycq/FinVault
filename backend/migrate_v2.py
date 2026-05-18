from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection


async def migrate_v2(conn: AsyncConnection):
    # 1. 创建 categories 表
    await conn.execute(text("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code VARCHAR(30) NOT NULL,
            name VARCHAR(100) NOT NULL,
            type VARCHAR(20) NOT NULL,
            sort_order INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(code, type)
        )
    """))

    # 2. 给 monthly_expense 表加 expense_type 列
    try:
        await conn.execute(text("""
            ALTER TABLE monthly_expense
            ADD COLUMN expense_type VARCHAR(20) NOT NULL DEFAULT 'necessary'
        """))
    except Exception:
        pass  # 列已存在，忽略

    # 3. 插入默认分类种子数据
    income_categories = [
        ("salary", "工资", 1),
        ("investment", "投资收益", 2),
        ("side_job", "副业", 3),
        ("rental", "租金", 4),
        ("interest", "利息", 5),
        ("bonus", "奖金", 6),
        ("other", "其他", 7),
    ]

    expense_categories = [
        ("food", "餐饮", 1),
        ("transport", "交通", 2),
        ("housing", "住房", 3),
        ("entertainment", "娱乐", 4),
        ("shopping", "购物", 5),
        ("medical", "医疗", 6),
        ("education", "教育", 7),
        ("insurance", "保险支出", 8),
        ("other", "其他", 9),
    ]

    for code, name, sort_order in income_categories:
        await conn.execute(text("""
            INSERT OR IGNORE INTO categories (code, name, type, sort_order, is_active)
            VALUES (:code, :name, 'income', :sort_order, 1)
        """), {"code": code, "name": name, "sort_order": sort_order})

    for code, name, sort_order in expense_categories:
        await conn.execute(text("""
            INSERT OR IGNORE INTO categories (code, name, type, sort_order, is_active)
            VALUES (:code, :name, 'expense', :sort_order, 1)
        """), {"code": code, "name": name, "sort_order": sort_order})
