# FinVault - 智能财务管理系统

一个简洁、美观的个人财务管理应用，帮助你轻松管理资产、收入和支出。

## 功能特性

### 总览仪表盘
- **总资产饼图** - 清晰展示资产构成（银行存款、股票、基金等）
- **总支出饼图** - 区分必要支出和想要支出
- 支持一键切换查看不同维度

### 资产管理
- 记录各类资产（存款、股票、基金、房产等）
- 支持自定义资产分类
- 追踪资产变化趋势

### 收入管理
- 动态收入分类（可自定义）
- 按月记录收入明细
- 支持多种收入来源

### 支出管理
- **必要支出** - 必须要花的钱（房租、餐饮、交通等）
- **想要支出** - 想要花的钱（娱乐、购物等）
- Tab 切换，清晰分类

### AI 助手（开发中）
- 智能财务分析
- 个性化建议

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python + FastAPI + SQLAlchemy (async) + SQLite |
| 前端 | Vue 3 + TypeScript + Vite + Naive UI + ECharts |
| AI | 支持 DeepSeek / Qwen / Claude / OpenAI |

## 快速开始

### 环境要求
- Python 3.10+
- Node.js 18+

### 安装与运行

```bash
# 1. 克隆项目
git clone https://github.com/your-username/finvault.git
cd finvault

# 2. 安装后端依赖
pip install -r requirements.txt

# 3. 配置环境变量（可选）
cp .env.example .env
# 编辑 .env 文件，配置 AI API Key

# 4. 启动后端
python run.py

# 5. 安装前端依赖
cd frontend
npm install

# 6. 启动前端
npm run dev
```

访问 http://localhost:5173 即可使用。

## 项目结构

```
FinVault/
├── backend/
│   ├── api/              # FastAPI 路由
│   ├── models/           # SQLAlchemy 数据模型
│   ├── schemas/          # Pydantic 数据验证
│   ├── services/         # 业务逻辑
│   ├── ai/               # AI 功能模块
│   ├── config.py         # 配置管理
│   └── main.py           # 应用入口
├── frontend/
│   └── src/
│       ├── views/        # 页面组件
│       ├── stores/       # Pinia 状态管理
│       ├── components/   # 通用组件
│       └── utils/        # 工具函数
├── data/                 # 数据库文件
└── requirements.txt      # Python 依赖
```

## 设计理念

- **简洁优先** - 从核心功能做起，先准确美观，再扩展
- **iOS 设计语言** - 简洁、和谐、一致的视觉体验
- **一目了然** - 每个页面只展示最重要的信息

## 开发计划

- [x] 总资产/总支出仪表盘
- [x] 资产管理
- [x] 收入管理（动态分类）
- [x] 支出管理（必要/想要）
- [ ] AI 财务分析助手
- [ ] 数据导出功能
- [ ] 多账户支持
- [ ] 预算管理

## License

MIT
