# Emotion Site — 情感交流平台

一个温暖治愈的情感表达与交流平台，让用户可以安全地分享情绪、获取共鸣，支持情绪帖子、评论回复、私信等社交功能。

**在线体验**：https://github.com/qixian5198/emotion-site

---

## 目录

- [功能特性](#功能特性)
- [技术栈](#技术栈)
- [项目结构](#项目结构)
- [快速开始](#快速开始)
- [安装部署](#安装部署)
- [默认账号](#默认账号)
- [数据库表结构](#数据库表结构)
- [API 接口文档](#api-接口文档)

---

## 功能特性

| 功能 | 说明 |
|------|------|
| 用户认证 | 注册、登录、登出、JWT Token |
| 情绪帖子 | 发布带情绪标签的帖子，支持私密/公开 |
| 评论系统 | 支持嵌套回复（最多一层嵌套） |
| 点赞功能 | 对帖子点赞/取消点赞 |
| 私信系统 | 用户间一对一私信，支持已读标记 |
| 个人主页 | 查看自己的帖子、编辑个人信息 |
| 情绪分类 | 开心😊 / 难过😢 / 焦虑😰 / 平静😌 / 感动🥹 / 生气😠 |

---

## 技术栈

### 后端

| 技术 | 版本 | 用途 |
|------|------|------|
| FastAPI | 0.104.1 | Web 框架 |
| SQLAlchemy | 2.0.23 | ORM（异步） |
| Alembic | 1.12.1 | 数据库迁移 |
| Pydantic | 2.5.0 | 数据验证 |
| python-jose | 3.3.0 | JWT 认证 |
| passlib | 1.7.4 | 密码加密 |
| uvicorn | 0.24.0 | ASGI 服务器 |

### 前端

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue 3 | 3.x | 框架 |
| Vite | 5.x | 构建工具 |
| TypeScript | 5.x | 类型支持 |
| Tailwind CSS | 3.x | 样式框架 |
| Pinia | 2.x | 状态管理 |
| Vue Router | 4.x | 路由 |
| Axios | - | HTTP 客户端 |

### 数据库

| 环境 | 引擎 | 连接字符串 |
|------|------|-----------|
| 开发 | SQLite | `sqlite+aiosqlite:///./emotion.db` |
| 生产 | PostgreSQL | `postgresql+asyncpg://user:pass@host:5432/db` |

### 测试

| 技术 | 用途 |
|------|------|
| pytest | 单元测试 |
| Playwright | E2E 浏览器测试 |
| pytest-cov | 覆盖率报告 |

---

## 项目结构

```
emotion-site/
├── backend/                          # FastAPI 后端
│   ├── main.py                       # 应用入口，注册路由
│   ├── config.py                     # Pydantic 配置（JWT密钥/数据库等）
│   ├── database.py                   # 数据库连接（异步 engine）
│   ├── models.py                     # SQLAlchemy 模型（User/Post/Comment/Message）
│   ├── schemas.py                    # Pydantic 序列化模型
│   ├── crud.py                       # 基础 CRUD 操作
│   ├── auth.py                       # JWT 密码加密/验证/Token 创建
│   ├── utils.py                      # 工具函数
│   ├── requirements.txt              # Python 依赖
│   ├── routers/                      # API 路由
│   │   ├── auth.py                   # /auth/register, /auth/login, /auth/me, /auth/logout
│   │   ├── posts.py                  # /posts CRUD + /posts?emotion_type=xxx
│   │   ├── comments.py               # /comments CRUD + 嵌套回复
│   │   └── messages.py               # /messages 私信（inbox/sent/read）
│   ├── app/
│   │   ├── core/
│   │   │   ├── config.py             # 应用核心配置
│   │   │   ├── dependencies.py       # 依赖注入（get_db, get_current_user）
│   │   │   └── security.py          # 安全工具
│   │   ├── database.py               # 数据库实例
│   │   ├── models/models.py          # 数据模型定义
│   │   ├── routers/                  # 路由
│   │   ├── schemas/                  # Pydantic 模型
│   │   └── services/                 # 业务逻辑服务
│   └── alembic/                      # 数据库迁移
│       ├── env.py
│       └── versions/
│           └── e9a5b8c2d1_initial_create_tables.py
│
├── frontend/                         # Vue 3 前端
│   ├── index.html                    # 入口 HTML
│   ├── package.json
│   ├── vite.config.js                # Vite 配置（代理到后端 :8000）
│   ├── tailwind.config.js            # Tailwind CSS 配置
│   ├── src/                          # 源代码
│   │   ├── index.css                 # 全局样式 + Tailwind 入口
│   │   ├── App.vue
│   │   └── store/useStore.js         # Pinia 状态管理
│   └── dist/                         # 构建产物（npm run build 输出）
│
├── tests/                            # 测试套件
│   ├── conftest.py                   # pytest 配置 + 测试 fixture
│   ├── test_auth.py                  # 认证接口测试
│   ├── test_posts.py                 # 帖子接口测试
│   ├── test_comments.py              # 评论接口测试
│   ├── test_messages.py              # 私信接口测试
│   ├── run_tests.py                  # 测试运行脚本
│   ├── playwright.config.ts          # Playwright E2E 配置
│   ├── e2e/                          # E2E 测试用例
│   │   └── navigation.spec.ts        # 页面导航测试
│   └── package.json
│
└── docs/                             # 项目文档
    ├── UI_DESIGN_SPEC.md             # UI/UX 设计规范
    └── USER_DOCUMENTATION.md         # 用户使用文档
```

---

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/qixian5198/emotion-site.git
cd emotion-site
```

### 2. 启动后端

```bash
cd backend

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 启动服务器（SQLite 数据库自动创建）
uvicorn main:app --reload --port 8000
```

后端启动后：
- API 地址：http://localhost:8000
- Swagger 文档：http://localhost:8000/docs
- ReDoc 文档：http://localhost:8000/redoc

### 3. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 开发服务器（会自动代理 API 到 :8000）
npm run dev
```

前端地址：http://localhost:5173

### 4. 运行测试

```bash
cd tests

# 安装测试依赖
pip install -r requirements.txt  # 如果没有装
pip install pytest pytest-asyncio aiosqlite httpx

# 运行单元测试
python run_tests.py

# 运行 E2E 测试（需先启动前后端）
npx playwright test
```

---

## 安装部署

### 环境变量配置

在 `backend/` 创建 `.env` 文件：

```bash
# 应用名称
APP_NAME="Emotion API"

# 生产环境设为 false
DEBUG=true

# 数据库连接
# 开发环境（SQLite）
DATABASE_URL=sqlite+aiosqlite:///./emotion.db
# 生产环境（PostgreSQL）
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/emotion

# JWT 密钥（生产环境必须修改！）
SECRET_KEY=your-secret-key-change-in-production

# JWT 配置
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS（逗号分隔）
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
```

### Docker 部署

**方式一：使用已有的 PostgreSQL Docker 容器**

```bash
# 假设已有容器，连接字符串：
DATABASE_URL=postgresql+asyncpg://postgres:difyai123456@localhost:5432/dify

# 启动后端
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

**方式二：Docker Compose（推荐）**

```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://postgres:password@db:5432/emotion
      - SECRET_KEY=your-production-secret-key
      - DEBUG=false
      - ALLOWED_ORIGINS=https://your-frontend-domain.com
    depends_on:
      - db

  frontend:
    build: ./frontend
    ports:
      - "5173:80"
    depends_on:
      - backend

  db:
    image: postgres:15
    environment:
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=emotion
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  pgdata:
```

```bash
docker-compose up -d
```

### Nginx 部署（生产环境）

```nginx
# /etc/nginx/conf.d/emotion-site.conf

upstream backend {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    # 前端静态文件
    location / {
        root /var/www/emotion-site/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # API 代理
    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 默认账号

| 角色 | 邮箱 | 密码 |
|------|------|------|
| 管理员 | admin@example.com | admin123 |
| 测试用户 | test@example.com | test123 |

> ⚠️ **生产环境请立即修改这些默认密码或删除测试账号。**

---

## 数据库表结构

系统共 4 张核心表，通过 SQLAlchemy ORM 定义，完整迁移脚本位于 `backend/alembic/versions/e9a5b8c2d1_initial_create_tables.py`。

### users（用户表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PRIMARY KEY | 用户 ID |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| email | VARCHAR(100) | UNIQUE, NOT NULL | 邮箱 |
| hashed_password | VARCHAR(255) | NOT NULL | 密码哈希（bcrypt） |
| full_name | VARCHAR(100) | NULL | 姓名 |
| is_active | BOOLEAN | DEFAULT TRUE | 账户是否激活 |
| is_verified | BOOLEAN | DEFAULT FALSE | 邮箱是否验证 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | DEFAULT NOW | 更新时间 |

**索引**：`idx_users_username`, `idx_users_email`, `idx_users_created_at`

### posts（帖子表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PRIMARY KEY | 帖子 ID |
| content | TEXT | NOT NULL | 正文内容 |
| emotion_type | VARCHAR(20) | NOT NULL | 情绪类型：happy/sad/anxious/calm/touched/angry |
| is_private | BOOLEAN | DEFAULT FALSE | 是否私密 |
| user_id | INTEGER | FK → users.id | 作者 ID |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | DEFAULT NOW | 更新时间 |

**索引**：`idx_posts_user_id`, `idx_posts_created_at`, `idx_posts_user_created`, `idx_posts_emotion_created`

### comments（评论表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PRIMARY KEY | 评论 ID |
| content | TEXT | NOT NULL | 评论内容 |
| user_id | INTEGER | FK → users.id | 评论者 ID |
| post_id | INTEGER | FK → posts.id | 所属帖子 ID |
| parent_id | INTEGER | FK → comments.id, NULL | 父评论 ID（NULL=顶级评论） |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | DEFAULT NOW | 更新时间 |

**特性**：支持嵌套回复（parent_id 指向自身），删除父评论会级联删除所有子回复。

**索引**：`idx_comments_user_id`, `idx_comments_post_id`, `idx_comments_parent_id`, `idx_comments_created_at`, `idx_comments_post_created`, `idx_comments_user_post`

### private_messages（私信表）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PRIMARY KEY | 消息 ID |
| content | TEXT | NOT NULL | 消息内容 |
| sender_id | INTEGER | FK → users.id | 发送者 ID |
| receiver_id | INTEGER | FK → users.id | 接收者 ID |
| is_read | BOOLEAN | DEFAULT FALSE | 是否已读 |
| created_at | DATETIME | DEFAULT NOW | 发送时间 |

**约束**：应用层禁止给自己发私信（`sender_id != receiver_id`）

**索引**：`idx_messages_sender_id`, `idx_messages_receiver_id`, `idx_messages_created_at`, `idx_messages_receiver_unread_created`, `idx_messages_sender_created`, `idx_messages_sender_receiver_created`, `idx_messages_receiver_sender_created`

---

## API 接口文档

> 完整接口文档（交互式）请访问 http://localhost:8000/docs

### 认证 `/auth`

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| POST | /auth/register | ❌ | 注册用户 |
| POST | /auth/login | ❌ | 登录获取 JWT |
| GET | /auth/me | ✅ | 获取当前用户信息 |
| PUT | /auth/me | ✅ | 更新当前用户信息 |
| POST | /auth/logout | ✅ | 登出 |

### 帖子 `/posts`

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| GET | /posts | ❌ | 获取帖子列表（支持分页/情绪过滤） |
| GET | /posts/{id} | ❌ | 获取单个帖子 |
| POST | /posts | ✅ | 创建帖子 |
| PUT | /posts/{id} | ✅ | 更新帖子（仅作者） |
| DELETE | /posts/{id} | ✅ | 删除帖子（仅作者） |

### 评论 `/comments`

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| GET | /comments | ❌ | 获取评论列表 |
| GET | /comments/{id} | ❌ | 获取单条评论 |
| POST | /comments | ✅ | 创建评论（parent_id 空=顶级，填 ID=回复） |
| PUT | /comments/{id} | ✅ | 更新评论（仅作者） |
| DELETE | /comments/{id} | ✅ | 删除评论（级联删除子回复） |

### 私信 `/messages`

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| POST | /messages | ✅ | 发送私信 |
| GET | /messages/inbox | ✅ | 获取收件箱 |
| GET | /messages/sent | ✅ | 获取发件箱 |
| GET | /messages/{id} | ✅ | 获取单条消息 |
| POST | /messages/{id}/read | ✅ | 标记消息为已读 |

### 情绪类型（emotion_type）

| 值 | 标签 | 含义 |
|-----|------|------|
| happy | 开心 | 正面情绪 |
| sad | 难过 | 负面情绪 |
| anxious | 焦虑 | 负面情绪 |
| calm | 平静 | 中性正面 |
| touched | 感动 | 正面情绪 |
| angry | 生气 | 负面情绪 |

---

## 许可证

MIT License