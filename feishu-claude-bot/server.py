"""
飞书 Claude 机器人 - 服务端
接收飞书消息 → 调用 Claude API → 返回回复
"""

import os
import json
import hashlib
import logging
from flask import Flask, request, jsonify
import requests
from anthropic import Anthropic
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 配置
FEISHU_APP_ID = os.getenv("FEISHU_APP_ID")
FEISHU_APP_SECRET = os.getenv("FEISHU_APP_SECRET")
FEISHU_VERIFICATION_TOKEN = os.getenv("FEISHU_VERIFICATION_TOKEN")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")

# Claude 客户端（支持自定义 API 地址）
claude_client = Anthropic(
    api_key=ANTHROPIC_API_KEY,
    base_url=ANTHROPIC_BASE_URL
)

# 存储用户对话历史（生产环境建议用 Redis）
user_conversations = {}


def get_tenant_access_token():
    """获取飞书 tenant_access_token"""
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": FEISHU_APP_ID,
        "app_secret": FEISHU_APP_SECRET
    }
    response = requests.post(url, json=payload)
    data = response.json()
    return data.get("tenant_access_token")


def send_feishu_message(chat_id, content, msg_type="text"):
    """发送消息到飞书"""
    token = get_tenant_access_token()
    url = "https://open.feishu.cn/open-apis/im/v1/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "receive_id": chat_id,
        "msg_type": msg_type,
        "content": json.dumps(content)
    }
    params = {"receive_id_type": "chat_id"}
    response = requests.post(url, headers=headers, json=payload, params=params)
    return response.json()


def chat_with_claude(user_id, user_message):
    """调用 Claude API 进行对话"""
    # 获取或初始化用户对话历史
    if user_id not in user_conversations:
        user_conversations[user_id] = []

    # 添加用户消息
    user_conversations[user_id].append({
        "role": "user",
        "content": user_message
    })

    # 保持对话历史在合理范围内（最近 20 条）
    if len(user_conversations[user_id]) > 20:
        user_conversations[user_id] = user_conversations[user_id][-20:]

    try:
        response = claude_client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=4096,
            messages=user_conversations[user_id]
        )

        assistant_message = response.content[0].text

        # 添加助手回复到历史
        user_conversations[user_id].append({
            "role": "assistant",
            "content": assistant_message
        })

        return assistant_message

    except Exception as e:
        logger.error(f"Claude API error: {e}")
        return f"抱歉，调用 Claude 时出错了：{str(e)}"


@app.route("/webhook", methods=["POST"])
def webhook():
    """飞书 Webhook 处理"""
    data = request.json

    # URL 验证（首次配置时飞书会发送）
    if "challenge" in data:
        return jsonify({"challenge": data["challenge"]})

    # 验证 token
    if data.get("token") != FEISHU_VERIFICATION_TOKEN:
        return jsonify({"error": "Invalid token"}), 403

    # 处理事件
    event = data.get("event", {})
    event_type = data.get("header", {}).get("event_type")

    if event_type == "im.message.receive_v1":
        message = event.get("message", {})
        msg_type = message.get("message_type")
        chat_id = message.get("chat_id")
        sender_id = event.get("sender", {}).get("sender_id", {}).get("open_id")

        # 只处理文本消息
        if msg_type == "text":
            content = json.loads(message.get("content", "{}"))
            user_text = content.get("text", "")

            logger.info(f"Received from {sender_id}: {user_text}")

            # 调用 Claude
            reply = chat_with_claude(sender_id, user_text)

            # 发送回复
            send_feishu_message(
                chat_id=chat_id,
                content={"text": reply}
            )

            logger.info(f"Replied to {sender_id}")

    return jsonify({"code": 0})


@app.route("/", methods=["GET"])
def index():
    """健康检查"""
    return "Feishu Claude Bot is running!"


if __name__ == "__main__":
    port = int(os.getenv("PORT", 3000))
    print("🤖 飞书 Claude 机器人启动中...")
    print(f"📍 Webhook 地址: http://localhost:{port}/webhook")
    app.run(host="0.0.0.0", port=port, debug=True)
