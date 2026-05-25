# 数据库 ER 图设计

## 数据库模型概览

使用 PostgreSQL 15+，支持 JSONB、全文搜索、地理空间扩展。

---

## Mermaid ER 图

```mermaid
erDiagram
    %% 用户相关
    users ||--o{ user_profiles : has
    users ||--o{ user_settings : has
    users ||--o{ emotion_records : "creates"
    users ||--o{ interventions : "receives"
    users ||--o{ crisis_alerts : "triggers"
    users ||--o{ auth_tokens : "has"
    users ||--o{ sessions : "has"

    user_profiles }o--|| users : belongs_to
    user_settings }o--|| users : belongs_to
    emotion_records }o--|| users : belongs_to
    interventions }o--|| users : belongs_to
    crisis_alerts }o--|| users : belongs_to
    auth_tokens }o--|| users : belongs_to
    sessions }o--|| users : belongs_to

    %% 情绪记录相关
    emotion_records ||--o{ emotion_tags : tagged_with
    emotion_records ||--o{ embeddings : "has"
    emotion_records ||--o{ attachments : "has"

    emotion_tags }o--|| emotion_records : belongs_to
    embeddings }o--|| emotion_records : belongs_to
    attachments }o--|| emotion_records : belongs_to

    %% 标签字典
    emotion_tags ||--|| emotion_tag_categories : "category_of"
    emotion_tag_categories ||--o{ emotion_tags : "contains"

    %% 干预方案相关
    interventions ||--o{ intervention_content : "has"
    interventions ||--o{ intervention_feedback : "receives"
    interventions ||--o{ intervention_tags : tagged_with

    intervention_content }o--|| interventions : belongs_to
    intervention_feedback }o--|| interventions : belongs_to
    intervention_tags }o--|| interventions : belongs_to

    intervention_content ||--|| content_types : "type_of"

    %% 干预标签字典
    intervention_tags ||--|| intervention_tag_categories : "category_of"
    intervention_tag_categories ||--o{ intervention_tags : "contains"

    %% AI服务相关
    ai_models ||--o{ model_versions : "has"
    ai_models ||--o{ predictions : "generates"
    model_versions ||--o{ predictions : "used_in"

    predictions ||--o{ emotion_records : "applied_to"
    predictions ||--o{ crisis_alerts : "generates"

    %% 聊天/对话相关
    conversations ||--o{ messages : "contains"
    conversations ||--o{ users : "participated_by"

    messages }o--|| conversations : belongs_to
    messages ||--o{ message_sentiment : "has_analysis"

    message_sentiment ||--|| sentiment_categories : "category"
    sentiment_categories ||--o{ message_sentiment : "classifies"

    %% 通知相关
    notifications ||--o{ notification_templates : "uses"
    notifications ||--o{ notification_events : "triggered_by"
    notifications ||--o{ users : "sent_to"

    notification_events ||--o{ notification_templates : "renders"

    %% 审计与日志
    audit_logs ||--o{ users : "performed_by"
    audit_logs ||--o{ emotion_records : "records_change"
    audit_logs ||--o{ interventions : "records_change"

    %% 系统配置
    system_configs ||--o{ config_history : "has_versions"

    %% 外键关系（补充）
    crisis_alerts ||--o{ ai_models : "predicted_by"
```

---

## 核心表结构说明

### 1. 用户模块 (users)

```
users
├── id (PK, UUID)
├── email (unique)
├── phone (unique, nullable)
├── username (unique, nullable)
├── password_hash
├── auth_provider (local/google/oauth)
├── status (active/inactive/suspended)
├── created_at
├── updated_at
└── last_login_at

user_profiles
├── id (PK)
├── user_id (FK → users.id)
├── display_name
├── avatar_url
├── birthdate (nullable)
├── gender (nullable)
├── timezone
├── locale
├── bio (text)
└── privacy_settings (JSONB)

user_settings
├── id (PK)
├── user_id (FK → users.id)
├── notifications_enabled (boolean)
├── crisis_alert_enabled (boolean)
├── daily_reminder_time (nullable)
├── ai_chat_enabled (boolean)
└── theme (light/dark/auto)

auth_tokens
├── id (PK)
├── user_id (FK → users.id)
├── token_hash
├── token_type (access/refresh/verify)
├── expires_at
├── revoked_at (nullable)
└── last_used_at

sessions
├── id (PK, session_id)
├── user_id (FK → users.id, nullable)
├── device_fingerprint (JSONB)
├── ip_address (inet)
├── user_agent
├── location (JSONB, nullable)
├── created_at
└── expired_at
```

### 2. 情绪记录模块 (emotion_records)

```
emotion_records
├── id (PK, UUID)
├── user_id (FK → users.id)
├── record_type (manual/auto/chat_analysis)
├── emotion_score (float, -1.0 to 1.0)  // 综合情绪值
├── primary_emotion_id (FK → emotion_tag_categories.id)
├── intensity (int, 1-10)
├── context (JSONB, triggers, situation)
├── notes (text, nullable)
├── recorded_at (timestamp with timezone)
├── created_at
└── updated_at

emotion_tags
├── id (PK)
├── record_id (FK → emotion_records.id)
├── tag_category_id (FK → emotion_tag_categories.id)
├── confidence (float, 0.0-1.0, for AI tags)

emotion_tag_categories
├── id (PK)
├── name (unique, e.g., "Joy", "Anxiety", "Anger", "Sadness", "Fear")
├── description (text)
├── color_hex (for UI)
├── sort_order
└── is_active

embeddings
├── id (PK)
├── record_id (FK → emotion_records.id, unique)
├── model_version (varchar)
├── vector (pgvector extension, dimension depends on model)
├── normalized (boolean)
└── created_at

attachments
├── id (PK)
├── record_id (FK → emotion_records.id)
├── file_type (audio/image/text/video)
├── file_url (S3 path)
├── file_size
├── mime_type
├── duration_seconds (for audio/video)
├── transcription (text, for audio)
├── created_at
```

### 3. 干预方案模块 (interventions)

```
interventions
├── id (PK, UUID)
├── user_id (FK → users.id)
├── title (varchar)
├── description (text)
├── intervention_type (recommendation/assignment/crisis)
├── source_type (manual/auto/preset)
├── priority (low/medium/high/critical)
├── status (pending/active/completed/dismissed)
├── scheduled_start_at (nullable)
├── scheduled_end_at (nullable)
├── completed_at (nullable)
├── feedback_rating (int 1-5, nullable)
├── feedback_notes (text, nullable)
├── created_at
└── updated_at

intervention_content
├── id (PK)
├── intervention_id (FK → interventions.id)
├── content_type (article/video/exercise/chat/audio)
├── content_url (external link or internal JSONB)
├── content_body (JSONB, structured content)
├── duration_minutes (int)
├── difficulty (beginner/intermediate/advanced)
├── language (default 'zh-CN')
└── created_at

intervention_tags
├── id (PK)
├── intervention_id (FK → interventions.id)
├── tag_category_id (FK → intervention_tag_categories.id)

intervention_tag_categories
├── id (PK)
├── name (e.g., "CBT", "Mindfulness", "Crisis", "Sleep", "Social Anxiety")
├── description
└── is_active
```

### 4. AI 模型与服务 (ai_models, predictions)

```
ai_models
├── id (PK)
├── name (e.g., "emotion-classifier-v2", "crisis-predictor-v1")
├── model_type (classification/regression/llm/embedding)
├── description (text)
├── created_at
└── is_active

model_versions
├── id (PK)
├── model_id (FK → ai_models.id)
├── version (semantic, e.g., "2.1.0")
├── storage_path (model artifact path)
├── metrics (JSONB, accuracy, f1, etc.)
├── deployed_at (timestamp)
└── is_production

predictions
├── id (PK, UUID)
├── record_id (FK → emotion_records.id, nullable)
├── conversation_id (FK → conversations.id, nullable)
├── model_version_id (FK → model_versions.id)
├── input_data (JSONB)
├── output_data (JSONB, prediction results)
├── confidence (float)
├── predicted_at
└── latency_ms (int)

crisis_alerts
├── id (PK, UUID)
├── user_id (FK → users.id)
├── alert_level (low/medium/high/critical)
├── trigger_condition (varchar)
├── predicted_by_model (FK → ai_models.id)
├── prediction_id (FK → predictions.id, nullable)
├── status (new/acknowledged/resolved/false_positive)
├── acknowledged_by (FK → users.id, staff)
├── resolved_at (nullable)
├── created_at
└── notes (text)
```

### 5. 对话系统 (conversations, messages)

```
conversations
├── id (PK, UUID)
├── user_id (FK → users.id)
├── agent_type (ai_chatbot/human_counselor/hybrid)
├── status (active/closed/archived)
├── started_at
├── ended_at (nullable)
└── metadata (JSONB)

messages
├── id (PK, UUID)
├── conversation_id (FK → conversations.id)
├── sender_type (user/agent/system)
├── sender_id (user_id or agent_id)
├── content (text)
├── message_type (text/audio/image/file)
├── created_at
└── is_read (boolean)

message_sentiment
├── id (PK)
├── message_id (FK → messages.id, unique)
├── sentiment_category_id (FK → sentiment_categories.id)
├── intensity (int)
├── confidence (float)
└── analyzed_at

sentiment_categories
├── id (PK)
├── name (e.g., "Positive", "Negative", "Neutral", "Anxious", "Hopeful")
├── description
└── color_hex
```

### 6. 通知系统 (notifications)

```
notifications
├── id (PK, UUID)
├── user_id (FK → users.id)
├── template_id (FK → notification_templates.id)
├── event_id (FK → notification_events.id, nullable)
├── channel (push/email/sms/in_app)
├── status (pending/sent/failed/read)
├── scheduled_send_at
├── sent_at (nullable)
├── delivered_at (nullable)
├── failed_reason (text, nullable)
└── metadata (JSONB)

notification_templates
├── id (PK)
├── name (unique)
├── channel
├── subject_template (for email)
├── body_template (mustache/Handlebars syntax)
├── language (default 'zh-CN')
└── variables (JSONB, list of supported placeholders)

notification_events
├── id (PK)
├── event_type (e.g., "crisis_alert", "intervention_assigned", "daily_summary")
├── payload (JSONB)
├── triggered_by (FK → users.id, staff or system)
├── triggered_at
└── processed_at (nullable)
```

### 7. 审计与安全 (audit_logs)

```
audit_logs
├── id (PK, bigserial)
├── user_id (FK → users.id, nullable)
├── action (e.g., "user.created", "emotion_record.deleted", "intervention.updated")
├── resource_type (table name)
├── resource_id (UUID or integer)
├── old_state (JSONB, nullable)
├── new_state (JSONB, nullable)
├── ip_address (inet)
├── user_agent (text)
├── created_at
└── metadata (JSONB)

system_configs
├── id (PK)
├── config_key (unique)
├── config_value (JSONB)
├── description (text)
├── is_editable (boolean)
├── updated_by (FK → users.id)
├── updated_at
└── version (for optimistic locking)

config_history
├── id (PK)
├── config_id (FK → system_configs.id)
├── old_value (JSONB)
├── new_value (JSONB)
├── changed_by (FK → users.id)
├── changed_at
```

---

## 索引策略

### 高频查询索引

```sql
-- users
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_created_at ON users(created_at DESC);

-- emotion_records
CREATE INDEX idx_emotion_records_user_id ON emotion_records(user_id);
CREATE INDEX idx_emotion_records_recorded_at ON emotion_records(recorded_at DESC);
CREATE INDEX idx_emotion_records_user_recorded ON emotion_records(user_id, recorded_at DESC);

-- embeddings (pgvector similarity search)
CREATE INDEX idx_embeddings_vector ON embeddings USING ivfflat (vector vector_cosine_ops);

-- conversations
CREATE INDEX idx_conversations_user_id_status ON conversations(user_id, status);
CREATE INDEX idx_conversations_started_at ON conversations(started_at DESC);

-- notifications
CREATE INDEX idx_notifications_user_status ON notifications(user_id, status);
CREATE INDEX idx_notifications_scheduled ON notifications(scheduled_send_at) WHERE status = 'pending';

-- crisis_alerts
CREATE INDEX idx_crisis_alerts_user_status ON crisis_alerts(user_id, status);
CREATE INDEX idx_crisis_alerts_created_at ON crisis_alerts(created_at DESC);
CREATE INDEX idx_crisis_alerts_level ON crisis_alerts(alert_level);

-- audit_logs (partitioned by month for large scale)
CREATE INDEX idx_audit_logs_user_action ON audit_logs(user_id, action);
CREATE INDEX idx_audit_logs_created_at ON audit_logs(created_at DESC);
```

---

## 分区考虑

对于超大表（audit_logs, emotion_records, messages），按时间分区：

```sql
-- 按月分区 emotion_records
CREATE TABLE emotion_records_y2025m05 PARTITION OF emotion_records
FOR VALUES FROM ('2025-05-01') TO ('2025-06-01');

-- 自动分区管理：使用 pg_partman 扩展或自定义脚本
```

---

## 数据保留策略

- **emotion_records**: 永久保留（用户数据）
- **messages**: 保留3年，归档后可删除
- **audit_logs**: 保留2年，之后归档到对象存储
- **embeddings**: 与emotion_records同步保留，可定期清理低维向量
- **sessions, auth_tokens**: 短期保留（90天），定期清理

---

## 安全性设计

- 敏感字段加密存储：`password_hash` 使用 bcrypt/argon2
- JSONB 字段中的 PII（个人信息）应用应用层加密
- 数据库连接 SSL 强制
- 行级安全策略（RLS）可按租户隔离（多租户场景）
- 定期备份：每日全量 + WAL 增量，保留30天

---

## 迁移管理（Alembic）

所有 DDL 变更通过 Alembic 迁移脚本管理，脚本按版本号排序，存储在 `migrations/versions/`。

---

## 性能基准

- 目标：单表 < 1000 万行时，查询 P99 < 50ms
- 单记录写入 < 20ms
- 情绪查询（用户最近30天）：< 100ms

---

*文档版本: 1.0 | 最后更新: 2025-05-25*</content>