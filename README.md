# 校园食堂智慧预订与营养分析系统

## 📋 系统要求

- 总要求：设计一个集点餐与健康管理于一体的食堂系统。支持用户按周/日预订餐食（生成取餐二维码）、后台库存备料预测、 以及基于用户订单自动生成的营养摄入分析报告（热量、蛋白质占比等）。需处理高并发下的订单写入，并建立菜品 原料与营养成分之间的关联模型。
- 针对给定的系统进行深度需求分析，设计系统架构图和详细的功能模块图；
- 针对需求分析，画出 E-R 图表示的概念模型，并将其转换为至少满足 3NF 的关系模式，设计逻辑严密、扩展性强的数据库模式；
- 系统中应能体现对数据库高级特性的应用（如触发器、存储过程、视图、事务控制及索引优化）；
- 系统应该有符合现代审美、交互流畅的用户界面（Web端或移动端均可）。

---

## 📚 学习文档（按阅读顺序）

### 🚀 快速开始

1. **快速开始.md** - 5步快速上手，立即运行项目
   - 环境配置
   - 数据库设置
   - 启动服务器

### 📖 深入学习

2. **完整学习指南.md** - 完整的技术栈说明和原理

   - 技术栈详解（FastAPI、PostgreSQL等）
   - 专业术语解释
   - 项目架构原理
   - 学习资源链接
3. **实现步骤详解.md** - 逐步实现指导

   - 每个模块的实现步骤
   - 代码框架说明
   - 关键学习点
4. **学习路径总结.md** - 学习路径规划

   - 8个阶段的学习计划
   - 代码文件说明
   - 完成检查清单

### 🔍 技术文档

5. **3NF_验证报告.md** - 数据库设计验证
   - 第三范式验证
   - 每个表的依赖分析

6. **启动测试指引.md** - 详细的启动和测试步骤
   - 数据库初始化
   - 后端服务启动
   - API测试方法
   - 常见问题解答

7. **登录和权限系统说明.md** - 认证和权限功能说明
   - 用户角色说明
   - JWT认证机制
   - 权限控制实现

8. **数据库结构变化总结.md** - 数据库版本变化记录
   - 表结构变化对比
   - 代码适配说明

9. **BUG修复记录.md** - 详细的Bug修复文档
   - 所有遇到的Bug记录
   - 问题原因和解决方案
   - 代码修改说明

---

## 🏗️ 项目结构

```
CampusCaf-Reservation-NutriAnalyt/
├── backend/                    # 后端代码
│   ├── main.py                # FastAPI应用入口
│   ├── config.py              # 配置文件
│   ├── database.py            # 数据库连接
│   ├── dao/                   # 数据访问层
│   │   ├── user_dao.py
│   │   ├── dish_dao.py
│   │   ├── order_dao.py
│   │   ├── ingredient_dao.py
│   │   └── nrv_dao.py
│   ├── services/              # 业务逻辑层
│   │   ├── order_service.py
│   │   ├── nutrition_service.py
│   │   └── preparation_service.py
│   ├── routes/                 # API路由层
│   │   ├── users.py
│   │   ├── dishes.py
│   │   ├── orders.py
│   │   └── nutrition.py
│   ├── schemas/                # 数据模型
│   │   ├── user_schema.py
│   │   ├── dish_schema.py
│   │   └── order_schema.py
│   └── utils/                 # 工具函数
│       └── qr_generator.py
├── sql/                       # SQL脚本
│   ├── triggers.sql          # 触发器
│   ├── procedures.sql        # 存储过程
│   ├── views.sql            # 视图
│   └── indexes.sql          # 索引
├── dining-system-v1.sql      # 数据库表结构
├── requirements.txt          # Python依赖
└── .env                      # 环境变量（需创建）
```

---

## 🎯 快速开始

### 1. 环境配置

```bash
# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库配置

1. 安装PostgreSQL
2. 创建数据库：`CREATE DATABASE campus_cafeteria;`
3. 执行SQL脚本：`psql -U postgres -d campus_cafeteria -f dining-system-v1.sql`
4. 创建 `.env`文件（将 `.env.example`文件转成.env然后添加数据库密码即可）

### 3. 启动服务器

```bash
python backend/main.py
```

访问：http://localhost:8000/docs

---

## 📝 实现状态

### ✅ 已完成

- [X] 项目结构搭建
- [X] 数据库连接配置
- [X] 基础代码框架
- [X] 学习文档

### 🚧 待实现（任务）

- [ ] 实现数据库高级特性（触发器、存储过程、视图、索引）
- [ ] 测试所有功能

---

## 🔑 关键技术栈

- **Python 3.8+** - 编程语言
- **FastAPI** - Web框架
- **PostgreSQL** - 数据库
- **psycopg2** - 数据库驱动
- **Pydantic** - 数据验证
- **qrcode** - 二维码生成

---

## 📖 学习建议

1. **先读文档**：按照文档顺序阅读，理解原理
2. **再写代码**：根据代码框架和TODO注释实现功能
3. **及时测试**：每个模块完成后立即测试
4. **查阅文档**：遇到问题查阅官方文档

---

## 🐛 常见问题

- 详见 `快速开始.md`的"常见问题"部分
- 详见 `启动测试指引.md`的"常见问题"部分
- 详见 `BUG修复记录.md`查看已修复的Bug和解决方案

---

## 📚 学习资源

- FastAPI文档：https://fastapi.tiangolo.com/zh/
- PostgreSQL文档：https://www.postgresql.org/docs/
- psycopg2文档：https://www.psycopg.org/docs/
