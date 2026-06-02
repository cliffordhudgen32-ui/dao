require('dotenv').config();
const express = require('express');
const Anthropic = require('@anthropic-ai/sdk');

const app = express();
app.use(express.json());

// 初始化 Claude 客户端（支持小米 MIMO 等第三方 API）
const claude = new Anthropic({
  apiKey: process.env.ANTHROPIC_API_KEY,
  baseURL: process.env.ANTHROPIC_BASE_URL || 'https://api.anthropic.com',
});

const MODEL_NAME = process.env.CLAUDE_MODEL || 'claude-3-sonnet-20240229';

// 存储每个用户的对话历史（简单内存存储，生产环境建议用 Redis）
const userConversations = new Map();

// 获取或创建用户对话历史
function getConversation(userId) {
  if (!userConversations.has(userId)) {
    userConversations.set(userId, []);
  }
  return userConversations.get(userId);
}

// 飞书获取 tenant_access_token
async function getTenantAccessToken() {
  const res = await fetch('https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      app_id: process.env.FEISHU_APP_ID,
      app_secret: process.env.FEISHU_APP_SECRET,
    }),
  });
  const data = await res.json();
  return data.tenant_access_token;
}

// 发送飞书消息
async function sendFeishuMessage(chatId, content, msgType = 'text') {
  const token = await getTenantAccessToken();
  const body = {
    receive_id: chatId,
    msg_type: msgType,
    content: typeof content === 'string' ? content : JSON.stringify(content),
  };

  const res = await fetch('https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=chat_id', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify(body),
  });
  return res.json();
}

// 调用 Claude API
async function chatWithClaude(userId, userMessage) {
  const conversation = getConversation(userId);

  // 添加用户消息到历史
  conversation.push({ role: 'user', content: userMessage });

  // 限制历史长度，避免 token 过多
  if (conversation.length > 20) {
    conversation.splice(0, conversation.length - 20);
  }

  try {
    const response = await claude.messages.create({
      model: MODEL_NAME,
      max_tokens: 2048,
      messages: conversation,
      system: '你是一个 helpful AI assistant，通过飞书与用户交流。请用简洁友好的方式回复。',
    });

    const assistantMessage = response.content[0].text;

    // 添加助手回复到历史
    conversation.push({ role: 'assistant', content: assistantMessage });

    return assistantMessage;
  } catch (error) {
    console.error('Claude API error:', error);
    // 移除失败的用户消息
    conversation.pop();
    return '抱歉，处理消息时出现错误，请稍后再试。';
  }
}

// 飞书事件回调处理
app.post('/webhook', async (req, res) => {
  const { type, challenge, event } = req.body;

  // URL 验证（首次配置时飞书会发送）
  if (type === 'url_verification') {
    return res.json({ challenge });
  }

  // 事件回调
  if (type === 'event_callback') {
    const { message, sender } = event;

    // 只处理文本消息
    if (message && message.message_type === 'text') {
      const content = JSON.parse(message.content);
      const userMessage = content.text;
      const chatId = message.chat_id;
      const userId = sender.sender_id.user_id;

      console.log(`收到消息: ${userMessage}`);

      // 异步处理，先返回 200 给飞书
      res.json({ code: 0 });

      // 调用 Claude 并回复
      try {
        const reply = await chatWithClaude(userId, userMessage);
        await sendFeishuMessage(chatId, JSON.stringify({ text: reply }));
        console.log(`已回复: ${reply.substring(0, 50)}...`);
      } catch (error) {
        console.error('回复失败:', error);
      }
      return;
    }
  }

  res.json({ code: 0 });
});

// 清除对话历史的命令
app.post('/clear', (req, res) => {
  userConversations.clear();
  res.json({ message: '对话历史已清除' });
});

// 健康检查
app.get('/health', (req, res) => {
  res.json({ status: 'ok', users: userConversations.size });
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`飞书 Claude 机器人已启动，监听端口 ${PORT}`);
  console.log(`Webhook 地址: http://your-domain:${PORT}/webhook`);
});
