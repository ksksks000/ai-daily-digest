"""推送渠道注册表。想加 Telegram/邮件，写一个类、注册进来即可。"""

from push.feishu import FeishuPusher

_REGISTRY = {
    "feishu": FeishuPusher,
}


def build_pusher(pusher_config):
    pusher_type = pusher_config["type"]
    if pusher_type not in _REGISTRY:
        raise ValueError(f"unknown pusher type: {pusher_type}")
    return _REGISTRY[pusher_type](pusher_config)
