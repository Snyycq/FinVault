ASSET_CATEGORIES = {
    "deposit": "存款",
    "stock": "股票",
    "fund": "基金",
    "bond": "债券",
    "real_estate": "房产",
    "insurance": "保险",
    "crypto": "数字货币",
    "other": "其他",
}

INCOME_CATEGORIES = {
    "salary": "工资",
    "investment": "投资收益",
    "side_job": "副业",
    "rental": "租金",
    "interest": "利息",
    "bonus": "奖金",
    "other": "其他",
}

EXPENSE_CATEGORIES = {
    "food": "餐饮",
    "transport": "交通",
    "housing": "住房",
    "entertainment": "娱乐",
    "shopping": "购物",
    "medical": "医疗",
    "education": "教育",
    "insurance": "保险支出",
    "other": "其他",
}


def get_category_label(category_map: dict, key: str) -> str:
    return category_map.get(key, key)
