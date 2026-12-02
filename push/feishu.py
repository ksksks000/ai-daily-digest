"""通过飞书群机器人 Webhook 推送日报。"""

import os

import requests


class FeishuPusher:
    def __init__(self, pusher_config):
        webhook_env = pusher_config.get("webhook_env", "FEISHU_WEBHOOK")
        webhook = os.environ.get(webhook_env)
        if not webhook:
            raise RuntimeError(f"environment variable {webhook_env} is not set")
        self.webhook = webhook

    def send(self, title, body):
        """发送消息卡片：标题栏 + Markdown 正文。"""
        resp = requests.post(
            self.webhook,
            json={
                "msg_type": "interactive",
                "card": {
                    "config": {"wide_screen_mode": True},
                    "header": {
                        "title": {"tag": "plain_text", "content": title},
                        "template": "blue",
                    },
                    "elements": [{"tag": "markdown", "content": body}],
                },
            },
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") not in (0, None):
            raise RuntimeError(f"feishu push failed: {data}")
