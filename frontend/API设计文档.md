# SignLang Live - API设计文档

## 1. API概览

### 1.1 基本信息
- **API版本**: v1.0
- **基础URL**: `https://api.signlang.live/v1`
- **协议**: HTTPS/WSS
- **数据格式**: JSON
- **字符编码**: UTF-8

### 1.2 API设计原则
- **RESTful设计**: 遵循REST架构原则
- **无状态**: 每个请求独立，不依赖服务器状态
- **统一接口**: 一致的请求/响应格式
- **幂等性**: GET、PUT、DELETE操作幂等
- **错误友好**: 清晰的错误信息和状态码

### 1.3 支持的内容类型
```
Content-Type: application/json
Content-Type: multipart/form-data (文件上传)
Content-Type: application/octet-stream (视频流)
```

## 2. 认证机制

### 2.1 JWT认证
```json
// 请求头格式
{
  "Authorization": "Bearer <JWT_TOKEN>",
  "Content-Type": "application/json"
}

// JWT Payload结构
{
  "sub": "user_id",
  "username": "用户名",
  "exp": 1640995200,
  "iat": 1640908800,
  "permissions": ["translate", "learn"]
}
```

### 2.2 获取访问令牌
```http
POST /auth/login
Content-Type: application/json

{
  "username": "user123",
  "password": "password123"
}

// 响应
{
  "success": true,
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 3600,
    "refresh_token": "refresh_token_here"
  }
}
```

### 2.3 匿名访问
- 基础翻译功能支持匿名访问
- 高级功能需要认证
- 匿名用户有严格的速率限制

## 3. REST API接口

### 3.1 健康检查

#### 3.1.1 系统健康状态
```http
GET /health
```

**响应示例**:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-31T10:30:00Z",
  "version": "1.0.0",
  "services": {
    "ai_model": {
      "status": "ready",
      "model_version": "i3d_wlasl_2000_v1.0"
    },
    "database": {
      "status": "connected",
      "response_time_ms": 15
    }
  }
}
```

#### 3.1.2 性能指标
```http
GET /health/metrics
Authorization: Bearer <token>
```

**响应示例**:
```json
{
  "requests_per_minute": 150,
  "average_response_time_ms": 245,
  "error_rate_percent": 0.5,
  "active_websocket_connections": 23,
  "model_inference_queue_size": 5
}
```

### 3.2 用户管理

#### 3.2.1 用户注册
```http
POST /auth/register
Content-Type: application/json

{
  "username": "newuser",
  "email": "user@example.com",
  "password": "securepassword",
  "preferences": {
    "language": "zh-CN",
    "theme": "light"
  }
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "user_id": "12345",
    "username": "newuser",
    "email": "user@example.com",
    "created_at": "2025-01-31T10:30:00Z"
  },
  "message": "用户注册成功"
}
```

#### 3.2.2 用户信息
```http
GET /users/profile
Authorization: Bearer <token>
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "user_id": "12345",
    "username": "testuser",
    "email": "user@example.com",
    "preferences": {
      "language": "zh-CN",
      "theme": "dark",
      "video_quality": "high"
    },
    "statistics": {
      "total_translations": 1542,
      "accuracy_score": 0.87,
      "last_active": "2025-01-31T09:15:00Z"
    }
  }
}
```

### 3.3 翻译服务

#### 3.3.1 单次视频翻译
```http
POST /translation/analyze
Authorization: Bearer <token>
Content-Type: multipart/form-data

{
  "video": <video_file>,
  "options": {
    "quality": "high",
    "return_confidence": true,
    "max_predictions": 5
  }
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "translation_id": "trans_67890",
    "predictions": [
      {
        "class_id": 1283,
        "word": "a lot",
        "confidence": 0.955,
        "start_time": 0.0,
        "end_time": 2.1
      },
      {
        "class_id": 45,
        "word": "later",
        "confidence": 0.821,
        "start_time": 0.0,
        "end_time": 2.1
      }
    ],
    "processing_time_ms": 342,
    "video_info": {
      "duration": 2.1,
      "fps": 30,
      "resolution": "640x480"
    }
  },
  "timestamp": "2025-01-31T10:30:00Z"
}
```

#### 3.3.2 获取翻译历史
```http
GET /translation/history?page=1&limit=20
Authorization: Bearer <token>
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "translations": [
      {
        "translation_id": "trans_67890",
        "result": "a lot",
        "confidence": 0.955,
        "created_at": "2025-01-31T10:30:00Z"
      }
    ],
    "pagination": {
      "current_page": 1,
      "total_pages": 5,
      "total_count": 95,
      "has_next": true
    }
  }
}
```

#### 3.3.3 删除翻译记录
```http
DELETE /translation/{translation_id}
Authorization: Bearer <token>
```

**响应示例**:
```json
{
  "success": true,
  "message": "翻译记录已删除"
}
```

### 3.4 学习模式

#### 3.4.1 获取词汇列表
```http
GET /learn/vocabulary?category=basic&level=beginner
Authorization: Bearer <token>
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "vocabulary": [
      {
        "class_id": 0,
        "word": "book",
        "category": "basic",
        "difficulty": "beginner",
        "description": "书本",
        "demo_video_url": "/static/demos/book.mp4"
      }
    ],
    "total_count": 150
  }
}
```

#### 3.4.2 提交学习结果
```http
POST /learn/practice
Authorization: Bearer <token>
Content-Type: application/json

{
  "word_id": 1283,
  "user_video": "<base64_encoded_video>",
  "practice_type": "word_practice"
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "score": 0.89,
    "feedback": "动作准确度很高，手部位置略微偏左",
    "correct_aspects": ["手形", "动作幅度"],
    "improvement_suggestions": ["注意手部位置", "动作更加流畅"]
  }
}
```

#### 3.4.3 学习进度
```http
GET /learn/progress
Authorization: Bearer <token>
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "overall_progress": 0.67,
    "categories": {
      "basic": {
        "progress": 0.85,
        "completed_words": 127,
        "total_words": 150
      },
      "intermediate": {
        "progress": 0.45,
        "completed_words": 89,
        "total_words": 200
      }
    },
    "recent_achievements": [
      {
        "achievement": "完成基础词汇",
        "date": "2025-01-30T15:20:00Z"
      }
    ]
  }
}
```

### 3.5 设置管理

#### 3.5.1 获取用户设置
```http
GET /settings
Authorization: Bearer <token>
```

#### 3.5.2 更新用户设置
```http
PUT /settings
Authorization: Bearer <token>
Content-Type: application/json

{
  "video_quality": "medium",
  "auto_save_history": true,
  "notification_enabled": false,
  "theme": "dark"
}
```

**响应示例**:
```json
{
  "success": true,
  "data": {
    "video_quality": "medium",
    "auto_save_history": true,
    "notification_enabled": false,
    "theme": "dark"
  },
  "message": "设置已更新"
}
```

## 4. WebSocket接口

### 4.1 连接建立

#### 4.1.1 WebSocket端点
```
wss://api.signlang.live/v1/ws/translate?token=<JWT_TOKEN>
```

#### 4.1.2 连接认证
```javascript
// 连接时传递认证令牌
const ws = new WebSocket('wss://api.signlang.live/v1/ws/translate?token=' + jwt_token);

// 或在连接后发送认证消息
ws.send(JSON.stringify({
  type: 'auth',
  data: {
    token: jwt_token
  }
}));
```

### 4.2 消息格式

#### 4.2.1 客户端消息格式
```json
{
  "type": "message_type",
  "data": {
    // 消息数据
  },
  "timestamp": "2025-01-31T10:30:00Z",
  "request_id": "req_12345" // 可选，用于关联请求响应
}
```

#### 4.2.2 服务器响应格式
```json
{
  "type": "response_type",
  "data": {
    // 响应数据
  },
  "timestamp": "2025-01-31T10:30:00Z",
  "request_id": "req_12345", // 如果客户端提供了request_id
  "success": true,
  "error": null
}
```

### 4.3 实时翻译

#### 4.3.1 发送视频帧
```json
// 客户端发送
{
  "type": "video_frame",
  "data": {
    "frame_data": "<base64_encoded_frame>",
    "sequence_number": 1,
    "timestamp": 1640995200.123,
    "frame_info": {
      "width": 640,
      "height": 480,
      "format": "jpeg"
    }
  }
}
```

#### 4.3.2 接收翻译结果
```json
// 服务器响应
{
  "type": "translation_result",
  "data": {
    "predictions": [
      {
        "class_id": 1283,
        "word": "a lot",
        "confidence": 0.955
      }
    ],
    "processing_time_ms": 125,
    "sequence_number": 1
  },
  "timestamp": "2025-01-31T10:30:00Z",
  "success": true
}
```

### 4.4 连接管理

#### 4.4.1 心跳检测
```json
// 客户端发送心跳
{
  "type": "ping",
  "data": {},
  "timestamp": "2025-01-31T10:30:00Z"
}

// 服务器响应
{
  "type": "pong",
  "data": {},
  "timestamp": "2025-01-31T10:30:00Z"
}
```

#### 4.4.2 连接状态通知
```json
// 服务器发送状态变更
{
  "type": "connection_status",
  "data": {
    "status": "connected", // connected, disconnected, reconnecting
    "message": "连接已建立",
    "active_connections": 45
  },
  "timestamp": "2025-01-31T10:30:00Z"
}
```

### 4.5 错误处理

#### 4.5.1 WebSocket错误消息
```json
{
  "type": "error",
  "data": {
    "code": "INVALID_FRAME_FORMAT",
    "message": "视频帧格式无效",
    "details": {
      "expected_format": "base64_jpeg",
      "received_format": "unknown"
    }
  },
  "timestamp": "2025-01-31T10:30:00Z",
  "success": false
}
```

## 5. 数据模型

### 5.1 用户模型
```json
{
  "user_id": "string",
  "username": "string",
  "email": "string",
  "created_at": "datetime",
  "last_active": "datetime",
  "preferences": {
    "language": "string",
    "theme": "string",
    "video_quality": "string",
    "auto_save_history": "boolean"
  },
  "statistics": {
    "total_translations": "integer",
    "accuracy_score": "float",
    "learning_progress": "float"
  }
}
```

### 5.2 翻译结果模型
```json
{
  "translation_id": "string",
  "user_id": "string",
  "predictions": [
    {
      "class_id": "integer",
      "word": "string",
      "confidence": "float",
      "start_time": "float",
      "end_time": "float"
    }
  ],
  "video_info": {
    "duration": "float",
    "fps": "integer",
    "resolution": "string",
    "file_size": "integer"
  },
  "processing_time_ms": "integer",
  "created_at": "datetime"
}
```

### 5.3 词汇模型
```json
{
  "class_id": "integer",
  "word": "string",
  "category": "string",
  "difficulty": "string",
  "description": "string",
  "demo_video_url": "string",
  "related_words": ["string"],
  "usage_frequency": "float"
}
```

### 5.4 学习进度模型
```json
{
  "user_id": "string",
  "word_id": "integer",
  "practice_count": "integer",
  "best_score": "float",
  "average_score": "float",
  "last_practiced": "datetime",
  "mastery_level": "string", // beginner, intermediate, advanced, mastered
  "practice_history": [
    {
      "score": "float",
      "timestamp": "datetime",
      "feedback": "string"
    }
  ]
}
```

## 6. 错误处理

### 6.1 HTTP状态码
```
200 OK - 请求成功
201 Created - 资源创建成功
400 Bad Request - 请求参数错误
401 Unauthorized - 认证失败
403 Forbidden - 权限不足
404 Not Found - 资源不存在
429 Too Many Requests - 请求过于频繁
500 Internal Server Error - 服务器内部错误
503 Service Unavailable - 服务不可用
```

### 6.2 错误响应格式
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "用户友好的错误描述",
    "details": {
      "field": "具体的错误信息",
      "validation_errors": ["字段验证错误"]
    },
    "request_id": "req_12345"
  },
  "timestamp": "2025-01-31T10:30:00Z"
}
```

### 6.3 常见错误代码
```json
{
  "INVALID_TOKEN": "无效的访问令牌",
  "TOKEN_EXPIRED": "访问令牌已过期",
  "INSUFFICIENT_PERMISSIONS": "权限不足",
  "INVALID_VIDEO_FORMAT": "不支持的视频格式",
  "VIDEO_TOO_LARGE": "视频文件过大",
  "PROCESSING_TIMEOUT": "处理超时",
  "MODEL_UNAVAILABLE": "AI模型暂不可用",
  "RATE_LIMIT_EXCEEDED": "请求频率超限",
  "VALIDATION_ERROR": "数据验证失败",
  "RESOURCE_NOT_FOUND": "资源不存在"
}
```

## 7. 速率限制

### 7.1 限制规则
```json
{
  "anonymous_users": {
    "requests_per_minute": 10,
    "video_uploads_per_hour": 5,
    "max_video_size_mb": 5
  },
  "authenticated_users": {
    "requests_per_minute": 60,
    "video_uploads_per_hour": 100,
    "max_video_size_mb": 25
  },
  "premium_users": {
    "requests_per_minute": 300,
    "video_uploads_per_hour": 500,
    "max_video_size_mb": 100
  }
}
```

### 7.2 速率限制响应头
```http
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1640995260
X-RateLimit-Window: 60
```

### 7.3 超限响应
```json
{
  "success": false,
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "请求过于频繁，请稍后再试",
    "details": {
      "limit": 60,
      "window_seconds": 60,
      "retry_after": 15
    }
  }
}
```

## 8. API版本管理

### 8.1 版本控制策略
- **URL版本控制**: `/v1/`, `/v2/`
- **向后兼容**: 维护旧版本至少6个月
- **弃用通知**: 提前3个月通知API弃用

### 8.2 版本信息头
```http
API-Version: 1.0
Supported-Versions: 1.0, 1.1
Deprecated-Versions: 0.9
```

### 8.3 版本变更日志
```json
{
  "v1.1": {
    "release_date": "2025-03-01",
    "changes": [
      "新增批量翻译接口",
      "优化WebSocket性能",
      "增加更多错误码"
    ]
  },
  "v1.0": {
    "release_date": "2025-01-31",
    "changes": [
      "初始版本发布"
    ]
  }
}
```

## 9. 测试用例

### 9.1 认证测试
```javascript
// 测试用例：用户登录
describe('POST /auth/login', () => {
  test('成功登录', async () => {
    const response = await request(app)
      .post('/auth/login')
      .send({
        username: 'testuser',
        password: 'testpass'
      });
      
    expect(response.status).toBe(200);
    expect(response.body.success).toBe(true);
    expect(response.body.data.access_token).toBeDefined();
  });
  
  test('用户名错误', async () => {
    const response = await request(app)
      .post('/auth/login')
      .send({
        username: 'wronguser',
        password: 'testpass'
      });
      
    expect(response.status).toBe(401);
    expect(response.body.success).toBe(false);
  });
});
```

### 9.2 翻译接口测试
```javascript
// 测试用例：视频翻译
describe('POST /translation/analyze', () => {
  test('成功翻译视频', async () => {
    const videoBuffer = fs.readFileSync('./test_video.mp4');
    
    const response = await request(app)
      .post('/translation/analyze')
      .set('Authorization', `Bearer ${validToken}`)
      .attach('video', videoBuffer, 'test.mp4');
      
    expect(response.status).toBe(200);
    expect(response.body.data.predictions).toBeDefined();
    expect(response.body.data.predictions.length).toBeGreaterThan(0);
  });
});
```

### 9.3 WebSocket测试
```javascript
// 测试用例：WebSocket连接
describe('WebSocket /ws/translate', () => {
  test('建立连接并接收消息', (done) => {
    const ws = new WebSocket(`ws://localhost:8000/ws/translate?token=${validToken}`);
    
    ws.on('open', () => {
      ws.send(JSON.stringify({
        type: 'video_frame',
        data: {
          frame_data: base64Frame,
          sequence_number: 1
        }
      }));
    });
    
    ws.on('message', (data) => {
      const message = JSON.parse(data);
      expect(message.type).toBe('translation_result');
      expect(message.success).toBe(true);
      done();
    });
  });
});
```

## 10. 集成示例

### 10.1 JavaScript SDK
```javascript
// SignLang API客户端
class SignLangAPI {
  constructor(apiKey, baseURL = 'https://api.signlang.live/v1') {
    this.apiKey = apiKey;
    this.baseURL = baseURL;
    this.websocket = null;
  }
  
  // 用户认证
  async login(username, password) {
    const response = await fetch(`${this.baseURL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ username, password })
    });
    
    const data = await response.json();
    if (data.success) {
      this.accessToken = data.data.access_token;
    }
    return data;
  }
  
  // 视频翻译
  async translateVideo(videoFile, options = {}) {
    const formData = new FormData();
    formData.append('video', videoFile);
    formData.append('options', JSON.stringify(options));
    
    const response = await fetch(`${this.baseURL}/translation/analyze`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.accessToken}`
      },
      body: formData
    });
    
    return await response.json();
  }
  
  // 建立WebSocket连接
  connectWebSocket(onMessage, onError) {
    this.websocket = new WebSocket(
      `wss://api.signlang.live/v1/ws/translate?token=${this.accessToken}`
    );
    
    this.websocket.onmessage = (event) => {
      const data = JSON.parse(event.data);
      onMessage(data);
    };
    
    this.websocket.onerror = (error) => {
      onError(error);
    };
  }
  
  // 发送视频帧
  sendFrame(frameData) {
    if (this.websocket && this.websocket.readyState === WebSocket.OPEN) {
      this.websocket.send(JSON.stringify({
        type: 'video_frame',
        data: {
          frame_data: frameData,
          timestamp: Date.now()
        }
      }));
    }
  }
}

// 使用示例
const api = new SignLangAPI();

// 登录
await api.login('username', 'password');

// 视频翻译
const result = await api.translateVideo(videoFile, {
  quality: 'high',
  return_confidence: true
});

// 实时翻译
api.connectWebSocket(
  (message) => {
    if (message.type === 'translation_result') {
      console.log('翻译结果:', message.data.predictions);
    }
  },
  (error) => {
    console.error('WebSocket错误:', error);
  }
);
```

### 10.2 Python SDK
```python
import requests
import websocket
import json
import base64
from typing import Dict, List, Optional

class SignLangAPI:
    """SignLang API Python客户端"""
    
    def __init__(self, base_url: str = "https://api.signlang.live/v1"):
        self.base_url = base_url
        self.access_token: Optional[str] = None
        self.session = requests.Session()
        
    def login(self, username: str, password: str) -> Dict:
        """用户登录"""
        response = self.session.post(
            f"{self.base_url}/auth/login",
            json={"username": username, "password": password}
        )
        
        data = response.json()
        if data.get("success"):
            self.access_token = data["data"]["access_token"]
            self.session.headers.update({
                "Authorization": f"Bearer {self.access_token}"
            })
        return data
        
    def translate_video(self, video_path: str, options: Dict = None) -> Dict:
        """视频翻译"""
        files = {"video": open(video_path, "rb")}
        data = {"options": json.dumps(options or {})}
        
        response = self.session.post(
            f"{self.base_url}/translation/analyze",
            files=files,
            data=data
        )
        
        return response.json()
        
    def get_vocabulary(self, category: str = None, level: str = None) -> Dict:
        """获取词汇列表"""
        params = {}
        if category:
            params["category"] = category
        if level:
            params["level"] = level
            
        response = self.session.get(
            f"{self.base_url}/learn/vocabulary",
            params=params
        )
        
        return response.json()

# 使用示例
api = SignLangAPI()

# 登录
login_result = api.login("username", "password")
print(f"登录结果: {login_result}")

# 翻译视频
translation_result = api.translate_video("test_video.mp4", {
    "quality": "high",
    "return_confidence": True
})
print(f"翻译结果: {translation_result}")
```

## 11. 性能基准

### 11.1 响应时间基准
```json
{
  "endpoints": {
    "GET /health": {
      "p50": "15ms",
      "p95": "50ms",
      "p99": "100ms"
    },
    "POST /translation/analyze": {
      "p50": "200ms",
      "p95": "500ms",
      "p99": "1000ms"
    },
    "WebSocket message": {
      "p50": "50ms",
      "p95": "150ms",
      "p99": "300ms"
    }
  }
}
```

### 11.2 吞吐量基准
```json
{
  "concurrent_users": {
    "100": {
      "requests_per_second": 1000,
      "error_rate": "0.1%"
    },
    "500": {
      "requests_per_second": 3000,
      "error_rate": "0.5%"
    },
    "1000": {
      "requests_per_second": 5000,
      "error_rate": "1.0%"
    }
  }
}
```

---

## API变更日志

### v1.0 (2025-01-31)
- 初始版本发布
- 实现基础认证功能
- 实现视频翻译接口
- 实现WebSocket实时翻译
- 实现学习模式接口

---

## 联系方式

- **技术支持**: tech-support@signlang.live
- **API文档**: https://docs.signlang.live/api
- **SDK下载**: https://github.com/signlang/sdk
- **问题反馈**: https://github.com/signlang/api/issues

---

*文档版本: v1.0*
*最后更新: 2025年1月31日*