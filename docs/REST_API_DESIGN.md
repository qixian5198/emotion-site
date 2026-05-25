# REST API 设计文档

## API 概览

- **Base URL**: `https://api.emotion-platform.com/v1`
- **协议**: HTTPS (TLS 1.3)
- **数据格式**: JSON (UTF-8)
- **认证方式**: Bearer Token (JWT) + API Key (服务端)
- **版本控制**: URL路径版本控制 (`/v1/`, `/v2/`)

---

## 通用约定

### 1. 请求头 (Required Headers)

```
Content-Type: application/json
Accept: application/json
Authorization: Bearer <jwt_token>
X-API-Key: <server_api_key>  # 仅服务端间调用
X-Request-ID: <uuid>          # 请求追踪
X-Locale: zh-CN               # 可选，默认 zh-CN
```

### 2. 响应格式

**成功响应:**
```json
{
  "data": { ... },
  "meta": {
    "request_id": "uuid",
    "timestamp": "2025-05-25T12:34:56Z",
    "version": "1.0"
  }
}
```

**错误响应:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input",
    "details": [
      {"field": "email", "issue": "must be a valid email address"}
    ],
    "request_id": "uuid"
  }
}
```

### 3. HTTP 状态码

| 状态码 | 含义 | 使用场景 |
|--------|------|----------|
| 200 | OK | 成功GET/PUT/PATCH |
| 201 | Created | 成功创建资源 |
| 204 | No Content | 成功删除资源 |
| 400 | Bad Request | 参数校验失败 |
| 401 | Unauthorized | 未认证或token过期 |
| 403 | Forbidden | 无权限访问 |
| 404 | Not Found | 资源不存在 |
| 409 | Conflict | 资源冲突（重复创建）|
| 422 | Unprocessable Entity | 业务逻辑错误 |
| 429 | Too Many Requests | 速率限制 |
| 500 | Internal Server Error | 服务器错误 |
| 503 | Service Unavailable | 服务维护中 |

### 4. 分页（Pagination）

列表接口统一分页参数：
```
GET /emotion-records?page=1&limit=20&sort=-recorded_at
```

响应包含：
```json
{
  "data": [...],
  "meta": {
    "page": 1,
    "limit": 20,
    "total": 153,
    "total_pages": 8,
    "has_next": true,
    "has_prev": false
  }
}
```

### 5. 速率限制

- 普通用户: 1000 req/hour
- 认证用户: 10000 req/hour
- 服务端API: 100000 req/hour

响应头:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 975
X-RateLimit-Reset: 1748227200
```

超限返回 `429`，包含 `Retry-After` 头。

---

## 认证 API (`/auth`)

### POST `/auth/register`

**描述**: 用户注册

**请求:**
```json
{
  "email": "user@example.com",
  "password": "secure_password",
  "display_name": "张三",
  "locale": "zh-CN"
}
```

**响应**: `201 Created`
```json
{
  "data": {
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "display_name": "张三",
      "created_at": "2025-05-25T12:00:00Z"
    },
    "tokens": {
      "access_token": "jwt_token",
      "refresh_token": "refresh_token",
      "expires_in": 3600
    }
  }
}
```

---

### POST `/auth/login`

**描述**: 用户登录

**请求:**
```json
{
  "email": "user@example.com",
  "password": "password"
}
```

**响应**: `200 OK`
```json
{
  "data": {
    "user": { ... },
    "tokens": { ... }
  }
}
```

---

### POST `/auth/refresh`

**描述**: 刷新access token

**请求:**
```json
{
  "refresh_token": "refresh_token"
}
```

**响应**: `200 OK`
```json
{
  "data": {
    "access_token": "new_jwt_token",
    "expires_in": 3600
  }
}
```

---

### POST `/auth/logout`

**描述**: 登出，吊销refresh token

**请求:** 无body
**响应:** `204 No Content`

---

## 用户 API (`/users`)

### GET `/users/me`

**描述**: 获取当前用户信息

**权限**: 需要认证

**响应**: `200 OK`
```json
{
  "data": {
    "id": "uuid",
    "email": "user@example.com",
    "display_name": "张三",
    "avatar_url": "https://cdn.example.com/avatars/uuid.jpg",
    "timezone": "Asia/Shanghai",
    "locale": "zh-CN",
    "settings": {
      "notifications_enabled": true,
      "crisis_alert_enabled": true
    },
    "created_at": "2025-05-25T12:00:00Z"
  }
}
```

---

### PATCH `/users/me`

**描述**: 更新当前用户信息

**请求:**
```json
{
  "display_name": "新昵称",
  "avatar_url": "https://new-avatar.jpg",
  "settings": {
    "notifications_enabled": false
  }
}
```

**响应**: `200 OK` (返回更新后的用户对象)

---

## 情绪记录 API (`/emotion-records`)

### POST `/emotion-records`

**描述**: 创建情绪记录（手动或自动）

**权限**: 需要认证

**请求:**
```json
{
  "record_type": "manual",
  "primary_emotion_id": 1,  // 1 = Joy
  "intensity": 7,
  "context": {
    "triggers": ["工作压力", "睡眠不足"],
    "location": "办公室",
    "social": true
  },
  "notes": "今天项目截止，感到焦虑",
  "recorded_at": "2025-05-25T10:30:00Z",
  "tags": [2, 5, 8]  // anxiety, tiredness, work-related
}
```

**响应**: `201 Created`
```json
{
  "data": {
    "id": "uuid",
    "user_id": "uuid",
    "record_type": "manual",
    "emotion_score": 0.35,
    "primary_emotion": {
      "id": 1,
      "name": "Joy",
      "color": "#FFD700"
    },
    "intensity": 7,
    "context": { ... },
    "notes": "今天项目截止，感到焦虑",
    "recorded_at": "2025-05-25T10:30:00Z",
    "tags": [...],
    "created_at": "2025-05-25T12:00:00Z"
  }
}
```

---

### GET `/emotion-records`

**描述**: 获取当前用户的情绪记录列表

**权限**: 需要认证

**查询参数**:
- `page` (int, default: 1)
- `limit` (int, default: 20, max: 100)
- `start_date` (ISO 8601)
- `end_date` (ISO 8601)
- `emotion_id` (int, filter by primary emotion)
- `tag_ids` (comma-separated ints)
- `sort` (string, prefix `-` for desc: `-recorded_at`, `intensity`)

**响应**: `200 OK`
```json
{
  "data": [
    { "id": "uuid", "primary_emotion": {...}, "recorded_at": "...", ... },
    ...
  ],
  "meta": {
    "page": 1,
    "limit": 20,
    "total": 153,
    "total_pages": 8,
    "has_next": true,
    "has_prev": false
  }
}
```

---

### GET `/emotion-records/{record_id}`

**描述**: 获取单条情绪记录详情

**响应**: `200 OK` 或 `404 Not Found`

---

### PATCH `/emotion-records/{record_id}`

**描述**: 更新情绪记录

**请求:** 可更新 `notes`, `context`, `tags` 等
**响应**: `200 OK`

---

### DELETE `/emotion-records/{record_id}`

**描述**: 删除情绪记录（软删除或硬删除，根据业务需求）
**响应**: `204 No Content`

---

### POST `/emotion-records/{record_id}/attachments`

**描述**: 为情绪记录上传附件（语音、图片）

**请求**: `multipart/form-data`
```
file: binary
file_type: "audio" | "image"
```

**响应**: `201 Created`
```json
{
  "data": {
    "id": "uuid",
    "file_type": "audio",
    "file_url": "https://cdn.example.com/attachments/uuid.mp3",
    "duration_seconds": 45,
    "transcription": "用户说的语音转文字内容...",
    "created_at": "2025-05-25T12:01:00Z"
  }
}
```

---

## 情绪分析 API (`/emotion-analysis`)

### POST `/emotion-analysis/text`

**描述**: 文本情绪分析（聊天内容或日记）

**权限**: 需要认证

**请求:**
```json
{
  "text": "今天心情很好，完成了重要项目",
  "language": "zh-CN"
}
```

**响应**: `200 OK`
```json
{
  "data": {
    "emotion_scores": {
      "joy": 0.85,
      "sadness": 0.05,
      "anger": 0.02,
      "fear": 0.03,
      "surprise": 0.05
    },
    "primary_emotion": {
      "id": 1,
      "name": "Joy",
      "confidence": 0.92
    },
    "intensity": 8,
    "keywords": ["完成", "项目", "高兴"],
    "embedding": [0.012, -0.034, ...]  // 可选，按需返回
  }
}
```

---

### POST `/emotion-analysis/audio`

**描述**: 语音情绪分析（上传音频文件）

**请求**: `multipart/form-data`
```
audio_file: binary (wav/mp3, max 10MB)
language: zh-CN
```

**响应**: `200 OK` (包含上述文本分析结果 + 音频特征)

---

### GET `/emotion-trends`

**描述**: 情绪趋势统计（日报、周报、月报）

**查询参数**:
- `period` (day|week|month, default: day)
- `start_date` (ISO 8601)
- `end_date` (ISO 8601)
- `group_by` (emotion|intensity|tag)

**响应**: `200 OK`
```json
{
  "data": [
    {
      "date": "2025-05-25",
      "dominant_emotion": "Joy",
      "average_intensity": 6.5,
      "emotion_distribution": {
        "joy": 0.6,
        "anxiety": 0.2,
        "sadness": 0.1,
        "anger": 0.05,
        "neutral": 0.05
      }
    },
    ...
  ]
}
```

---

## AI 聊天 API (`/ai-chat`)

### POST `/ai-chat/conversations`

**描述**: 创建新对话

**请求:**
```json
{
  "initial_message": "我今天感到焦虑，怎么办？",
  "context": {
    "recent_emotions": [{"emotion": "anxiety", "intensity": 8, "recorded_at": "..."}]
  }
}
```

**响应**: `201 Created`
```json
{
  "data": {
    "conversation_id": "uuid",
    "first_response": {
      "message_id": "uuid",
      "content": "听到您感到焦虑，我理解这很难受。可以告诉我具体发生了什么吗？",
      "sender": "agent",
      "created_at": "2025-05-25T12:00:00Z"
    }
  }
}
```

---

### POST `/ai-chat/conversations/{conv_id}/messages`

**描述**: 发送消息并获取AI回复

**权限**: 用户只能访问自己的对话

**请求:**
```json
{
  "content": "最近工作压力很大，经常失眠",
  "attachments": [
    {
      "type": "audio",
      "url": "https://cdn.example.com/attachments/voice.mp3",
      "duration": 30
    }
  ]
}
```

**响应**: `200 OK` (流式或非流式)
```json
{
  "data": {
    "user_message": {
      "id": "uuid",
      "content": "...",
      "sent_at": "2025-05-25T12:01:00Z"
    },
    "agent_response": {
      "id": "uuid",
      "content": "工作压力确实会影响睡眠...建议尝试...",
      "suggested_interventions": [
        {"type": "exercise", "title": "4-7-8呼吸法", "duration": 10}
      ],
      "crisis_flag": false,
      "sent_at": "2025-05-25T12:01:30Z"
    }
  }
}
```

---

### GET `/ai-chat/conversations`

**描述**: 获取对话列表

**响应**: `200 OK` (分页)

---

### GET `/ai-chat/conversations/{conv_id}`

**描述**: 获取对话详情（消息历史）

---

## 干预方案 API (`/interventions`)

### GET `/interventions/recommendations`

**描述**: 获取个性化干预推荐

**权限**: 需要认证

**查询参数**:
- `emotion_id` (int)
- `intensity` (int, 1-10)
- `limit` (int, default: 10)

**响应**: `200 OK`
```json
{
  "data": [
    {
      "id": "uuid",
      "title": "正念呼吸练习",
      "type": "exercise",
      "description": "5分钟呼吸练习，帮助缓解焦虑",
      "duration_minutes": 5,
      "difficulty": "beginner",
      "tags": ["mindfulness", "anxiety-relief"],
      "rating": 4.8,
      "completion_rate": 0.75
    },
    ...
  ]
}
```

---

### POST `/interventions`

**描述**: 分配干预方案给用户（管理员或系统）

**权限**: Admin / Therapist

**请求:**
```json
{
  "user_id": "uuid",
  "intervention_type": "recommendation",
  "title": "每日感恩练习",
  "description": "每天记录3件好事",
  "content": {
    "type": "exercise",
    "steps": ["列出3件好事", "写下原因", "感受情绪变化"]
  },
  "scheduled_start_at": "2025-05-26T00:00:00Z",
  "priority": "medium"
}
```

**响应**: `201 Created`

---

### PATCH `/interventions/{intervention_id}/status`

**描述**: 更新干预状态（完成/忽略等）

**请求:**
```json
{
  "status": "completed",
  "feedback_rating": 5,
  "feedback_notes": "很有帮助，每天坚持"
}
```

**响应**: `200 OK`

---

## 危机预警 API (`/crisis-alerts`)

### GET `/crisis-alerts`

**描述**: 获取危机预警列表（用户查看自己的，管理员查看全部）

**权限**: 需要认证

**响应**: `200 OK`
```json
{
  "data": [
    {
      "id": "uuid",
      "alert_level": "high",
      "trigger_condition": "suicidal_ideation_detected",
      "status": "new",
      "created_at": "2025-05-25T11:00:00Z",
      "recommended_action": "立即联系心理危机干预热线"
    },
    ...
  ]
}
```

---

### POST `/crisis-alerts/{alert_id}/acknowledge`

**描述**: 用户或管理员确认预警

**请求:** (无body)
**响应**: `200 OK`

---

### POST `/crisis-alerts/{alert_id}/resolve`

**描述**: 解决预警

**请求:**
```json
{
  "resolution_notes": "已联系用户并提供紧急支持"
}
```

**响应**: `200 OK`

---

## 通知 API (`/notifications`)

### GET `/notifications`

**描述**: 获取用户通知列表

**响应**: `200 OK`
```json
{
  "data": [
    {
      "id": "uuid",
      "title": "新干预方案已分配",
      "body": "您有一份新的推荐干预方案待查看",
      "channel": "push",
      "status": "read",
      "created_at": "2025-05-25T10:00:00Z"
    },
    ...
  ]
}
```

---

### PATCH `/notifications/{notification_id}/read`

**描述**: 标记通知为已读

**响应**: `200 OK`

---

## 数据导出 API (`/export`)

### POST `/export/emotion-data`

**描述**: 导出用户情绪数据（支持多种格式）

**请求:**
```json
{
  "format": "csv" | "json" | "pdf",
  "start_date": "2025-01-01",
  "end_date": "2025-05-25",
  "include_attachments": false
}
```

**响应**: `202 Accepted` (异步任务)
```json
{
  "data": {
    "task_id": "uuid",
    "status": "processing",
    "download_url": null
  }
}
```

用户通过轮询或WebSocket获取下载链接。

---

## 管理员 API (`/admin`)

需要 `admin` 角色权限。

### GET `/admin/users`

**描述**: 用户管理（列表、搜索、状态更新）

---

### GET `/admin/analytics/overview`

**描述**: 平台总体数据统计

**响应**:
```json
{
  "data": {
    "total_users": 12543,
    "active_users_last_30d": 8734,
    "total_emotion_records": 456789,
    "avg_daily_records": 1522,
    "crisis_alerts_last_7d": 23,
    "intervention_completion_rate": 0.68
  }
}
```

---

### GET `/admin/analytics/emotion-stats`

**描述**: 全局情绪分布统计

**响应**: 情绪分布聚合数据

---

## 健康检查 API

### GET `/health`

**描述**: 服务健康状态

**响应**: `200 OK`
```json
{
  "status": "healthy",
  "timestamp": "2025-05-25T12:00:00Z",
  "checks": {
    "database": "healthy",
    "redis": "healthy",
    "ai_model": "healthy"
  }
}
```

---

### GET `/ready`

**描述**: 就绪检查（所有依赖就绪后可接收流量）

**响应**: `200 OK` 或 `503 Service Unavailable`

---

## 错误码列表

| 错误码 | HTTP状态 | 说明 |
|--------|----------|------|
| AUTH_001 | 401 | 无效或过期的token |
| AUTH_002 | 403 | 权限不足 |
| VAL_001 | 400 | 参数验证失败 |
| RES_001 | 404 | 资源不存在 |
| RES_002 | 409 | 资源已存在 |
| RATE_001 | 429 | 触发速率限制 |
| AI_001 | 503 | AI服务暂时不可用 |
| AI_002 | 422 | AI分析失败 |
| CRISIS_001 | 400 | 危机预警已处理 |

---

## API 版本演进策略

- **v1**: 初始版本，MVP功能
- **v2**: 引入 GraphQL 可选端点，增强过滤器
- **废弃策略**: 至少6个月预警期，提供兼容层

---

## SDK 支持

计划提供官方SDK:
- Python: `emotion-sdk`
- JavaScript/TypeScript: `@emotion/sdk`
- Swift (iOS), Kotlin (Android)

---

## 实施优先级

### Phase 1 (MVP)
- `/auth/*`
- `/users/me`
- `/emotion-records` (CRUD)
- `/health`, `/ready`

### Phase 2
- `/emotion-analysis/*`
- `/ai-chat/*`
- `/interventions/*`
- `/crisis-alerts`

### Phase 3
- `/notifications`
- `/export`
- `/admin/*`
- 性能优化与缓存

---

*文档版本: 1.0 | 最后更新: 2025-05-25*</content>