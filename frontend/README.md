# 校园食堂系统 - 前端

基于 Vue 3 + Vite + Tailwind CSS 构建的现代化前端应用。

## 🚀 快速开始

### 1. 安装依赖

```bash
cd frontend
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

访问：http://localhost:3000

### 3. 构建生产版本

```bash
npm run build
```

## 📁 项目结构

```
frontend/
├── src/
│   ├── api/           # API接口封装
│   ├── components/    # 组件
│   ├── router/       # 路由配置
│   ├── stores/       # 状态管理
│   ├── views/        # 页面组件
│   ├── App.vue       # 根组件
│   ├── main.js       # 入口文件
│   └── style.css     # 全局样式
├── index.html
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## 🎯 功能页面

- **首页** (`/`) - 系统介绍和快速导航
- **用户管理** (`/users`) - 创建和管理用户
- **菜品浏览** (`/dishes`) - 查看所有可用菜品
- **创建订单** (`/create-order`) - 选择菜品和餐次，创建订单
- **我的订单** (`/my-orders`) - 查看当前用户的所有订单
- **订单详情** (`/order/:oid`) - 查看订单详情和营养分析
- **备料预测** (`/preparation`) - 查看未来N天的食材需求预测

## 🔧 技术栈

- **Vue 3** - 渐进式JavaScript框架
- **Vite** - 下一代前端构建工具
- **Vue Router** - 官方路由管理器
- **Tailwind CSS** - 实用优先的CSS框架
- **Axios** - HTTP客户端

## 📝 注意事项

1. **后端服务**：确保后端服务运行在 `http://localhost:8000`
2. **代理配置**：Vite已配置代理，API请求会自动转发到后端
3. **用户选择**：创建订单前需要在"用户管理"中选择用户

## 🐛 常见问题

### 端口被占用

修改 `vite.config.js` 中的 `port` 配置。

### API请求失败

检查后端服务是否正常运行，以及CORS配置是否正确。

