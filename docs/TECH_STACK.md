# 技术栈选型说明

## 项目概述
AI驱动的情绪支持与心理预警平台，面向用户提供情绪追踪、危机预测、个性化干预等功能。

---

## 1. 前端技术栈

### 1.1 Web 应用
- **框架**: Next.js 14 (App Router)
  - 理由：服务端渲染(SSR)提升首屏性能，内置API路由简化架构，React生态成熟
  - 类型安全：TypeScript
- **状态管理**: Zustand
  - 理由：轻量、简单，避免Redux的样板代码，适合中小型应用
- **UI组件库**: Radix UI + Tailwind CSS
  - 理由：无障碍支持好，高度可定制，性能优秀
- **图表可视化**: Recharts / D3.js
  - 情绪数据可视化、趋势分析
- **实时通信**: Socket.IO Client
  - 实时聊天、危机预警推送

### 1.2 移动端
- **原生方案**: React Native
  - 跨平台开发效率高，与Web技术栈共享逻辑
- **或 PWA**: 渐进式Web应用，降低维护成本

---

## 2. 后端技术栈

### 2.1 主服务层
- **语言**: Python 3.11+
  - AI/ML生态完善，数据处理能力强
- **Web框架**: FastAPI
  - 异步支持、自动OpenAPI文档、性能优秀
  - 类型提示完善，适合微服务架构
- **ORM**: SQLAlchemy + Alembic
  - 成熟稳定，迁移管理好
- **异步任务**: Celery + Redis
  - 后台任务处理：情绪分析、模型训练、报告生成

### 2.2 微服务划分（按业务域）
1. **User Service**: 用户管理、认证授权
2. **Emotion Service**: 情绪记录、分析、趋势
3. **AI Service**: 情绪识别、危机预测、聊天机器人
4. **Intervention Service**: 干预方案管理、推荐引擎
5. **Notification Service**: 推送、预警、消息队列
6. **Analytics Service**: 报表、数据统计

### 2.3 API网关
- **Kong / Traefik**
  - 统一入口、限流、鉴权、监控
- **gRPC网关**: 内部服务间通信（高性能场景）

---

## 3. 数据存储层

### 3.1 关系型数据库
- **PostgreSQL 15+**
  - 主数据库，存储用户、情绪记录、干预方案等结构化数据
  - 理由：ACID支持、JSONB类型、地理空间扩展PostGIS（可选）
  - 读写分离 + 连接池（PgBouncer）

### 3.2 缓存层
- **Redis 7+**
  - 会话缓存、热点数据、限流计数器、实时订阅
  - Redis Streams处理消息队列

### 3.3 向量数据库（AI专用）
- **Qdrant / pgvector**
  - 存储用户情绪嵌入向量，支持相似度检索
  - 用于情绪聚类、个性化推荐

### 3.4 对象存储
- **MinIO / AWS S3**
  - 用户上传的附件（语音日记、图片等）
  - 模型文件、备份归档

---

## 4. AI/ML 技术栈

### 4.1 模型服务
- **框架**: PyTorch / TensorFlow
- **模型部署**: TorchServe / TensorFlow Serving
  - 或 ONNX Runtime 加速推理
- **GPU推理**: NVIDIA Triton（多模型、批处理）

### 4.2 大语言模型
- **本地部署**: Llama 3 / ChatGLM3（通过vLLM或TGI部署）
- **云API**: OpenAI / Anthropic（作为backup）
- **embedding**: sentence-transformers / OpenAI embeddings

### 4.3 MLOps
- **实验跟踪**: MLflow / Weights & Biases
- **特征存储**: Feast（可选）
- **模型注册**: MLflow Model Registry

---

## 5. 基础设施与运维

### 5.1 容器化与编排
- **容器**: Docker
- **编排**: Kubernetes (k8s)
  - 自动扩缩容、服务发现、配置管理
- **Helm**: 应用部署包管理

### 5.2 监控与日志
- **指标监控**: Prometheus + Grafana
- **日志**: ELK Stack (Elasticsearch, Logstash, Kibana)
  - 或 Loki + Grafana（轻量方案）
- **分布式追踪**: Jaeger / OpenTelemetry
- **错误追踪**: Sentry

### 5.3 CI/CD
- **仓库**: GitHub / GitLab
- **流水线**: GitHub Actions / GitLab CI
  - 自动化测试、镜像构建、蓝绿部署
- **质量门禁**: SonarQube（代码质量）、Trivy（安全扫描）

### 5.4 网络与安全
- **CDN**: Cloudflare / AWS CloudFront
- **WAF**: 防SQL注入、XSS
- **TLS**: Let's Encrypt自动证书
- **Secrets管理**: HashiCorp Vault / AWS Secrets Manager

---

## 6. 开发与协作

### 6.1 开发环境
- **本地**: Docker Compose一键启动所有依赖
- **热重载**: 开发环境代码变更自动热重载

### 6.2 代码质量
- **格式化**: Black (Python), Prettier (JS/TS)
- **Linting**: Ruff, ESLint, mypy
- **类型检查**: 严格TypeScript配置

### 6.3 测试策略
- **单元测试**: pytest (Python), Jest (JS/TS)
- **集成测试**: Testcontainers（真实依赖）
- **E2E测试**: Playwright
- **覆盖率要求**: >= 80%

---

## 7. 技术选型权衡小结

| 组件 | 选型 | 理由 | 备选 |
|------|------|------|------|
| 前端框架 | Next.js | SSR、生态、性能 | Nuxt.js, Remix |
| 后端框架 | FastAPI | 异步、自动文档、类型安全 | Django REST, Spring Boot |
| 数据库 | PostgreSQL | 功能全、JSONB、PostGIS | MySQL, CockroachDB |
| 缓存 | Redis | 成熟、丰富数据结构 | KeyDB, Dragonfly |
| 消息队列 | Celery+Redis | 简单、与缓存复用 | RabbitMQ, Kafka |
| 向量数据库 | Qdrant | 云原生、性能好 | Milvus, pgvector |
| 模型服务 | TorchServe | PyTorch官方、易用 | Triton, ONNX |
| 编排 | Kubernetes | 标准、生态丰富 | Docker Swarm, Nomad |
| 监控 | Prometheus+Grafana | 行业标准、易扩展 | Datadog, NewRelic |

---

## 8. 演进路径建议

### Phase 1 (MVP)
- 单体应用 (FastAPI + PostgreSQL + Redis)
- 基础情绪追踪 + 简单AI分析
- 无微服务化

### Phase 2 (增长期)
- 引入消息队列异步处理
- 读写分离数据库
- 前后端分离，Next.js独立部署

### Phase 3 (规模化)
- 微服务拆分
- Kubernetes部署
- 引入向量数据库、链路追踪

---

*设计原则：适度超前，避免过度工程；优先选择团队熟悉的技术；云原生、自动化、可观测性是核心目标。*</content>