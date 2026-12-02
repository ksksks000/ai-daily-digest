"""主流程：拉取更新 → 汇总 → LLM 整理成口语化日报 → 推送。"""

import os
from datetime import datetime, timedelta, timezone

import yaml

from push import build_pusher
from sources import build_source
from summarizer import summarize


def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_env(path=".env"):
    """把本地 .env 里的 KEY=VALUE 读进环境变量（已存在的环境变量优先）。"""
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def main(config_path="config.yaml", since=None):
    load_env()
    config = load_config(config_path)

    if since is None:
        # 默认看过去 24 小时内的更新（Actions 每天跑一次，正好覆盖）
        since = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()

    updates = []
    for source_config in config.get("sources", []):
        source = build_source(source_config)
        try:
            updates.extend(source.fetch(since=since))
        except Exception as exc:  # 单个源挂了不影响其他源
            print(f"[warn] source {source_config.get('type')} failed: {exc}")

    if not updates:
        no_update_text = config.get("behavior", {}).get("no_update_message")
        if no_update_text:
            title = f"AI 工具日报 · {datetime.now():%Y-%m-%d}"
            body = "过去 24 小时没有值得汇报的更新。"
            for pusher_config in config.get("push", []):
                build_pusher(pusher_config).send(title, body)
        return

    summary = summarize(raw_updates=updates, summarizer_config=config.get("summarizer", {}))
    # 标题里固定带关键词，满足飞书机器人的自定义关键词校验
    title = f"AI 工具日报 · {datetime.now():%Y-%m-%d}"

    for pusher_config in config.get("push", []):
        build_pusher(pusher_config).send(title, summary)


if __name__ == "__main__":
    main()
