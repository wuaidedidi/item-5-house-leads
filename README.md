# 家装客户线索跟进与报价系统

## 🛠 技术栈
- Frontend: Vue 3 + Vite + Element Plus
- Backend: Python FastAPI + SQLAlchemy 2.x
- Database: MySQL 8

## 项目摘要
本项目面向家装公司的一线业务协同，覆盖客户线索、量房预约、设计报价、合同跟进、回访维护、客户分层与业绩统计全链路。

**Slogan: 让每一个家装线索都能被看见、被推进、被成交。**

## 🏗️ 系统架构
```mermaid
flowchart LR
    A[浏览器前端 Vue 3] --> B[FastAPI API]
    B --> C[SQLAlchemy 2.x]
    C --> D[(MySQL 8)]
    B --> E[认证与权限]
    B --> F[客户线索]
    B --> G[量房预约]
    B --> H[报价方案]
    B --> I[合同跟进]
    B --> J[回访任务]
    B --> K[销售看板]
```

核心职责：
- 前端：登录、线索列表、详情抽屉、报价弹窗、回访日历、销售看板、个人中心
- 后端：统一响应体、JWT 登录、角色权限、业务流程编排、数据库读写
- 数据库：存储用户、线索、预约、报价、合同、回访、分层、目标和沟通日志

## 💾 数据设计
```mermaid
erDiagram
    users ||--o{ leads : assigned
    customer_segments ||--o{ leads : segment
    leads ||--o{ measurement_appointments : has
    leads ||--o{ quote_plans : has
    leads ||--o{ contracts : has
    leads ||--o{ followup_tasks : has
    leads ||--o{ communication_logs : has
    quote_plans ||--o{ contracts : references
    contracts ||--o{ followup_tasks : links
    users ||--o{ sales_targets : owns
```

关键表：
- `leads`
- `measurement_appointments`
- `quote_plans`
- `contracts`
- `followup_tasks`
- `customer_segments`
- `sales_targets`
- `communication_logs`

数据库配置：
- Type: MySQL 8
- Host: `mysql`
- Port: `3306`
- Database: `house_leads`

## 🚀 启动指南 (How to Run)
1. 进入 `environment/` 目录。
2. 执行：`docker build -t house-leads .`
3. 执行：`docker run --name house-leads -p 8000:8000 house-leads`
4. 打开浏览器访问 `http://localhost:8000`

## 🔗 服务地址 (Services)
- Frontend: http://localhost:8000
- Backend Swagger: http://localhost:8000/docs

## 🧪 测试账号
- Admin: admin / 123456

## 📌 接口说明
- `POST /api/auth/login` 登录
- `GET /api/auth/me` 获取当前用户
- `GET /api/dashboard/overview` 销售看板
- `GET /api/leads` 客户线索列表
- `POST /api/leads` 新建线索
- `GET /api/leads/{id}` 线索详情
- `POST /api/appointments` 量房预约
- `POST /api/quotes` 报价方案
- `POST /api/contracts` 合同跟进
- `GET /api/followups/calendar` 回访日历

## 🔧 专业工程实践
- 统一响应格式：`{ code, message, data }`
- 后端日志：标准 `logging` 输出到 stdout
- 输入校验：FastAPI/Pydantic 严格校验
- 错误处理：业务错误友好提示，删除前做关联检查
- 数据持久化：MySQL Volume 持久化
- 初始化数据：首次启动自动创建管理员和演示数据
- 权限控制：管理员、客户顾问、设计师、财务人员分角色展示

## 🐳 Docker 交付说明
- 镜像构建目录：`environment/`
- 容器服务端口：`8000`
- 启动命令：`docker build -t house-leads . && docker run --name house-leads -p 8000:8000 house-leads`
