# 飞书 Claude 机器人

在飞书中直接与 Claude 对话的机器人。

## 快速开始

### 1. 安装依赖

```bash
cd feishu-claude-bot
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入你的配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：
```
FEISHU_APP_ID=cli_xxxxxx
FEISHU_APP_SECRET=xxxxxx
FEISHU_VERIFICATION_TOKEN=xxxxxx
ANTHROPIC_API_KEY=sk-ant-xxxxx
```

### 3. 启动服务

```bash
python server.py
```

### 4. 配置 localtunnel

```bash
npx localtunnel --port 5000
```

### 5. 配置飞书开放平台

1. 登录 [飞书开放平台](https://open.feishu.cn/app)
2. 进入你的应用 → 事件配置
3. 请求地址填入：`https://xxxx.loca.lt/webhook`
4. 添加事件：`im.message.receive_v1`（接收消息）
5. 权限管理中开通：
   - `im:message`（获取与发送单聊、群组消息）
   - `im:message:send_as_bot`（以应用的身份发消息）

## 获取配置信息

### 飞书 App ID / App Secret
1. 登录 https://open.feishu.cn/app
2. 进入你的应用 → 凭证与基础信息
3. 复制 App ID 和 App Secret

### Verification Token
1. 进入你的应用 → 事件配置
2. 在页面上找到 Verification Token

### Anthropic API Key
1. 登录 https://console.anthropic.com/settings/keys
2. 创建或复制你的 API Key

## 使用方法

在飞书中找到你的机器人，直接发消息即可！

## 注意事项

- 本地测试需要保持 `python server.py` 和 `localtunnel` 运行
- 对话历史保存在内存中，重启服务会清空
- Claude API 调用会产生费用
