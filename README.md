# CampusCaf – 校园食堂智慧预订与营养分析系统

> **一站式点餐 · 备料预测 · 营养分析**

本项目为数据库系统课程设计，演示如何利用 **FastAPI + PostgreSQL + Vue 3** 快速构建一套「线上订餐→后厨备料→营养分析」的完整闭环系统。

![](frontend/public/preview.png)

---

## 目录

1. [功能速览](#功能速览)
2. [快速起步（5 分钟）](#快速起步5分钟)
3. [手动部署流程](#手动部署流程)
4. [常见问题](#常见问题)

---

## 功能速览

| 角色   | 功能                                           |
| ------ | ---------------------------------------------- |
| 学生   | 在线订餐 · 订单二维码 · 历史营养报告         |
| 管理员 | 菜品/原料管理 · 订单确认/统计 · 备料预测报表 |

核心亮点

* **多对多建模**：`dishes ↔ ingredients`，自动计算菜品 NRV 占比
* **触发器**：更新配方时实时重算营养数据
* **事务**：订单写入主表/明细表保证原子性
* **JWT + RBAC**：无状态认证与角色权限控制

---

## 快速起步（5 分钟）

> 适合只想跑起来体验的同学

```bash
# 1. 克隆项目（建议国内镜像）
git clone https://github.com/yourname/CampusCaf-Reservation.git
cd CampusCaf-Reservation-NutriAnalyt

# 2. 创建 Python 虚拟环境
python -m venv venv
venv/Scripts/activate	# 如果出错就venv/Scripts/activate.bat

# 3. 安装后端依赖
pip install -r requirements.txt

# 4. 安装前端依赖
cd frontend
npm install   
cd ..

# 5. 启动 PostgreSQL（本机已装可跳过）
#  ➜ 创建数据库
createdb campus_cafeteria

#  ➜ 导入结构 + 初始化数据
psql -d campus_cafeteria -f sql/cafeteria-v2.sql
psql -d campus_cafeteria -f sql/add_dish_available.sql
psql -d campus_cafeteria -f sql/insert.sql
psql -d campus_cafeteria -f sql/auth_schema.sql

# 6. 配置环境变量
cp backend/.env.example backend/.env   # 按需修改 DB 密码

# 7. 启动后端（在主目录下）
python -m backend.main

# 8. 启动前端
cd frontend
npm run dev          # http://localhost:3000
```
