# AI Daily Digest

每天自动追踪 pi agent、DeepSeek Harness、Claude Code、Codex 等工具的更新，
用 LLM 整理成口语化中文日报，推送到飞书。

## 本地运行

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=你的key
export OPENAI_BASE_URL=https://opencode.ai/zen/go/v1  # 如果用 OpenCode Go
export FEISHU_WEBHOOK=你的飞书群机器人Webhook
python main.py
```

## 部署到 GitHub Actions

1. 把仓库设为 **Private**；
2. 在仓库 Settings → Secrets and variables → Actions 添加：
   - `OPENAI_API_KEY`
   - `OPENAI_BASE_URL`（用 OpenCode Go 填 `https://opencode.ai/zen/go/v1`）
   - `FEISHU_WEBHOOK`
3. 推送后，每天北京时间 9:00 自动运行；也可以在 Actions 页面手动触发补跑。

## 加新信息源 / 换模型 / 加推送渠道

- **加信息源**：在 `sources/` 写一个适配器类（提供 `fetch(since)` 方法），在 `sources/__init__.py` 注册，再往 `config.yaml` 加一行；
- **换模型**：只改 `config.yaml` 里的 `model`；
- **加推送渠道**：在 `push/` 写一个类（提供 `send(text)` 方法），注册并加配置。
