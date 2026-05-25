# Emotion Site 部署操作手册

## 1. 概述

本文档提供情感交流网站（Emotion Site）的完整部署指南。系统架构包括：
- **前端**: React 18 + Vite, 使用 nginx 提供静态文件
- **后端**: FastAPI (Python 3.11), 异步 SQLAlchemy
- **数据库**: PostgreSQL 15 (生产推荐)
- **容器编排**: Docker Compose

## 2. 前置条件

### 必需软件
- Docker 20.10+
- Docker Compose 2.0+
- Git (用于获取代码)
- curl 或 wget (用于健康检查)

### 系统要求
- Linux/macOS/Windows（支持 Docker Desktop）
- 至少 2GB 可用内存
- 至少 10GB 磁盘空间

## 3. 项目结构

```
emotion-site/
├── docker-compose.yml          # 容器编排配置
├── .env.example               # 环境变量模板
├── .env                       # 实际环境变量（不提交到版本控制）
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                # FastAPI 应用入口
│   ├── config.py              # 配置模块
│   ├── crud.py                # 数据库操作
│   └── ...                   # 其他应用代码
│
├── frontend/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   ├── vite.config.js
│   ├── src/                  # React 源代码
│   └── dist/                 # 构建输出（自动生成）
```

## 4. 部署步骤

### 4.1 获取代码

```bash
git clone <repository-url> emotion-site
cd emotion-site
```

### 4.2 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，设置以下关键变量：
# - DB_PASSWORD: 数据库密码（生产环境必须更改）
# - SECRET_KEY: JWT 密钥（使用 openssl rand -hex 32 生成）
# - ALLOWED_ORIGINS: 允许的 CORS 来源
```

**生产环境注意事项**：
- `SECRET_KEY` 必须使用强随机字符串，长度至少 32 字符
- `DB_PASSWORD` 使用高强度密码
- `ALLOWED_ORIGINS` 应仅包含实际访问域名

### 4.3 构建并启动服务

```bash
# 构建镜像并启动所有服务
docker-compose up -d --build

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f database
```

### 4.4 运行数据库迁移（如需要）

如果应用包含 Alembic 迁移脚本：

```bash
docker-compose exec backend alembic upgrade head
```

### 4.5 验证部署

```bash
# 检查后端健康状态（应返回 {"status":"healthy"}）
curl http://localhost:8000/health

# 检查前端是否可访问
curl http://localhost:80 | grep -i "<title>"

# 检查 API 端点（需要认证）
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}'
```

### 4.6 访问应用

- **前端界面**: http://localhost (或 http://localhost:80)
- **API 文档**: http://localhost:8000/docs (Swagger UI)
- **API 文档 (ReDoc)**: http://localhost:8000/redoc

## 5. 常用操作

### 5.1 停止服务

```bash
# 停止所有服务（容器保留）
docker-compose stop

# 停止并删除所有容器、网络
docker-compose down

# 停止并删除所有容器、网络和卷（数据将丢失！）
docker-compose down -v
```

### 5.2 更新应用

```bash
# 1. 拉取最新代码
git pull

# 2. 重新构建并重启
docker-compose up -d --build

# 3. 如有数据库变更，运行迁移
docker-compose exec backend alembic upgrade head
```

### 5.3 查看日志

```bash
# 实时查看所有服务日志
docker-compose logs -f

# 查看特定服务最近 100 行日志
docker-compose logs --tail=100 backend

# 查看崩溃容器的日志
docker-compose logs backend
```

### 5.4 进入容器

```bash
# 进入后端容器
docker-compose exec backend /bin/bash

# 进入前端容器
docker-compose exec frontend /bin/sh

# 进入数据库容器（谨慎操作）
docker-compose exec database psql -U emotion_user -d emotion_db
```

### 5.5 备份数据库

```bash
# 备份 PostgreSQL 数据库
docker-compose exec database pg_dump -U emotion_user emotion_db > backup_$(date +%Y%m%d_%H%M%S).sql

# 恢复数据库
docker-compose exec -T database psql -U emotion_user -d emotion_db < backup_file.sql
```

### 5.6 性能监控

```bash
# 查看容器资源使用情况
docker stats

# 查看容器详细信息
docker-compose top

# 查看 Docker 系统信息
docker system df
```

## 6. 生产环境配置建议

### 6.1 使用外部数据库

对于生产部署，建议使用云托管的 PostgreSQL 服务（如 AWS RDS、Google Cloud SQL）而非容器内数据库。

修改 `docker-compose.yml`：
1. 注释掉 `database` 服务
2. 设置环境变量 `DATABASE_URL=postgresql://user:password@host:5432/dbname`
3. 移除后端服务对 database 的 `depends_on`

### 6.2 持久化数据

确保数据卷已正确配置：
```yaml
volumes:
  - postgres_data:/var/lib/postgresql/data  # 数据库数据持久化
```

### 6.3 使用反向代理 (Nginx/Traefik)

在生产环境中，应在 Docker 前端外再加一层反向代理，用于：
- SSL/TLS 终止
- 静态资源 CDN 缓存
- 请求限流和 WAF

示例 Nginx 配置（外部代理）：
```nginx
server {
    listen 443 ssl http2;
    server_name api.emotionsite.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 6.4 日志管理

配置 Docker 日志驱动以收集容器日志：

```yaml
services:
  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

生产环境建议使用 ELK、Loki 等集中式日志系统。

### 6.5 安全加固

1. **使用非 root 用户运行容器**（已在 Dockerfile 中实现）
2. **定期更新基础镜像**：`docker-compose pull && docker-compose up -d`
3. **设置资源限制**：
   ```yaml
   services:
     backend:
       deploy:
         resources:
           limits:
             cpus: '1.0'
             memory: 1G
   ```
4. **配置只读文件系统**（如适用）：
   ```yaml
   read_only: true
   ```
5. **使用私有镜像仓库**存储构建的镜像

## 7. 健康检查与监控

### 7.1 健康检查端点

后端应用应实现 `/health` 端点，返回：
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "database": "connected"
}
```

Docker Compose 已配置自动健康检查。

### 7.2 检查服务状态

```bash
# 查看所有容器状态
docker-compose ps

# 检查特定容器健康状态
docker inspect -f '{{.State.Health.Status}}' emotion-site-backend
```

### 7.3 监控指标

建议为后端添加 Prometheus 指标端点（如 `/metrics`），并使用 cAdvisor + Prometheus + Grafana 监控容器资源。

## 8. 故障排除

### 8.1 容器无法启动

```bash
# 查看容器错误日志
docker-compose logs backend

# 检查端口冲突
netstat -tlnp | grep :80
netstat -tlnp | grep :8000

# 释放端口
docker-compose down
```

### 8.2 数据库连接失败

```bash
# 检查数据库容器状态
docker-compose ps database

# 验证连接参数
docker-compose exec backend python -c "
import os
from sqlalchemy import create_engine
engine = create_engine(os.getenv('DATABASE_URL'))
conn = engine.connect()
print('Database connection OK')
conn.close()
"
```

### 8.3 前端无法访问后端 API

1. 确认 `VITE_API_URL` 环境变量正确
2. 检查后端 CORS 配置（`ALLOWED_ORIGINS`）
3. 确认后端服务健康检查通过
4. 检查网络连接：`docker network inspect emotion-site_emotion-network`

### 8.4 权限问题

```bash
# 修复文件权限
sudo chown -R 1000:1000 ./backend
sudo chmod -R 755 ./backend

# 清理 Docker 缓存
docker system prune -a --volumes
```

### 8.5 镜像拉取失败

```bash
# 检查 Docker 登录状态
docker info | grep Username

# 重新登录
docker login registry.example.com

# 强制重新拉取
docker-compose pull --ignore-pull-failures
```

### 8.6 资源不足

```bash
# 清理未使用的资源
docker system prune -a

# 调整 Docker Desktop 资源限制（GUI 设置）
# 或修改 daemon.json:
# {
#   "default-runtime": "runc",
#   "runtimes": {
#     "runc": {
#       "path": "runc"
#     }
#   }
# }
```

## 9. 备份与恢复

### 9.1 数据库完整备份

```bash
# 备份所有数据
docker-compose exec database pg_dumpall -U postgres > full_backup_$(date +%Y%m%d).sql

# 备份单个数据库
docker-compose exec database pg_dump -U ${DB_USER} ${DB_NAME} > db_backup_$(date +%Y%m%d_%H%M%S).sql
```

### 9.2 配置文件备份

```bash
tar -czf config_backup_$(date +%Y%m%d).tar.gz \
  .env \
  docker-compose.yml \
  backend/ \
  frontend/
```

### 9.3 恢复

```bash
# 恢复数据库
docker-compose exec -T database psql -U postgres -f full_backup_20240101.sql

# 恢复配置文件（停止服务后）
docker-compose down
tar -xzf config_backup_20240101.tar.gz
docker-compose up -d
```

## 10. 安全和合规

### 10.1 密钥轮换

- 定期轮换 `SECRET_KEY`（每 90 天）
- 轮换后需重新生成所有现有 JWT 令牌

### 10.2 漏洞扫描

```bash
# 使用 Trivy 扫描镜像
trivy image emotion-site-backend:latest
trivy image emotion-site-frontend:latest
```

### 10.3 访问控制

- 使用 Docker Swarm 或 Kubernetes 实现生产级编排时配置网络策略
- 限制数据库端口仅对后端服务开放
- 使用 secrets 管理敏感信息（避免 .env 文件）

## 11. 更新日志

- **2024-01-01**: 初始版本，支持 Docker Compose 部署
- 功能: 后端 FastAPI、前端 React、PostgreSQL、Nginx
- 架构: 三容器架构，健康检查，持久化存储

## 12. 联系与支持

如有部署问题，请：
1. 查阅本文档的故障排除章节
2. 检查项目 README.md
3. 在项目 GitHub Issues 中提交详细错误信息
4. 联系运维团队: ops@example.com

---

**最后更新**: 2024-01-01
**版本**: 1.0.0