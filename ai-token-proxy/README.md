# AI Token Proxy - AI模型API代理中转站

一个支持多AI模型的API代理中转站，统一接口，简化调用。

## ✨ 功能特性

- 🔐 **API密钥管理** - 安全的密钥存储和验证
- 🔄 **多模型支持** - OpenAI、Claude、Gemini等主流模型
- 🚀 **高性能** - 基于Node.js的异步处理
- 🛡️ **安全防护** - Helmet安全头、CORS、速率限制
- 📊 **日志记录** - 完整的请求日志和错误追踪
- 🌐 **统一接口** - 标准化的API格式

## 📦 安装

```bash
cd ai-token-proxy
npm install
```

## ⚙️ 配置

1. 复制环境变量示例文件：

```bash
cp .env.example .env
```

2. 编辑 `.env` 文件，填入你的API密钥：

```env
# 访问中转站的API密钥
API_KEY=your_proxy_api_key_here

# OpenAI配置
OPENAI_API_KEY=sk-your-openai-api-key

# Claude配置  
CLAUDE_API_KEY=sk-ant-your-claude-api-key

# Gemini配置
GEMINI_API_KEY=your-gemini-api-key
```

## 🚀 启动

```bash
# 开发模式
npm run dev

# 生产模式
npm start
```

服务默认运行在 `http://localhost:3000`

## 📖 API文档

### 健康检查

```bash
GET /health
```

响应：
```json
{
  "status": "ok",
  "timestamp": "2024-01-01T00:00:00.000Z"
}
```

### 获取支持的模型

```bash
GET /api/v1/models
Authorization: Bearer your_api_key
```

### OpenAI兼容接口

```bash
POST /api/v1/chat/completions
Authorization: Bearer your_api_key
Content-Type: application/json

{
  "model": "gpt-4",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ]
}
```

### Claude接口

```bash
POST /api/v1/messages
Authorization: Bearer your_api_key
Content-Type: application/json

{
  "model": "claude-3-opus-20240229",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ],
  "max_tokens": 1024
}
```

### Gemini接口

```bash
POST /api/v1/gemini
Authorization: Bearer your_api_key
Content-Type: application/json

{
  "model": "gemini-pro",
  "messages": [
    {"role": "user", "content": "Hello!"}
  ]
}
```

## 🔧 配置说明

| 环境变量 | 说明 | 默认值 |
|---------|------|--------|
| PORT | 服务端口 | 3000 |
| API_KEY | 访问中转站的密钥 | - |
| OPENAI_API_KEY | OpenAI API密钥 | - |
| CLAUDE_API_KEY | Claude API密钥 | - |
| GEMINI_API_KEY | Gemini API密钥 | - |
| RATE_LIMIT_WINDOW_MS | 速率限制窗口(ms) | 900000 |
| RATE_LIMIT_MAX_REQUESTS | 最大请求数 | 100 |

## 📁 项目结构

```
ai-token-proxy/
├── src/
│   ├── index.js        # 主入口
│   ├── proxy.js        # 代理处理
│   ├── providers.js    # 提供商配置
│   ├── auth.js         # 认证中间件
│   └── logger.js       # 日志配置
├── .env.example        # 环境变量示例
├── package.json
└── README.md
```

## 🤝 使用示例

### 使用curl测试

```bash
# 测试OpenAI接口
curl -X POST http://localhost:3000/api/v1/chat/completions \
  -H "Authorization: Bearer your_api_key" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "说声你好"}]
  }'

# 测试Claude接口
curl -X POST http://localhost:3000/api/v1/messages \
  -H "Authorization: Bearer your_api_key" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "claude-3-haiku-20240229",
    "messages": [{"role": "user", "content": "说声你好"}],
    "max_tokens": 100
  }'
```

### Python示例

```python
import requests

response = requests.post(
    "http://localhost:3000/api/v1/chat/completions",
    headers={
        "Authorization": "Bearer your_api_key",
        "Content-Type": "application/json"
    },
    json={
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": "Hello!"}]
    }
)

print(response.json())
```

## ⚠️ 注意事项

1. **安全**：请勿将 `.env` 文件提交到版本控制
2. **密钥**：定期轮换API密钥
3. **费用**：注意各AI模型的使用费用
4. **限制**：根据需要调整速率限制参数

## 📄 License

MIT
