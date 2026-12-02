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

## Web 配置中心（GitHub Pages）

`docs/index.html` 是一个自托管的配置页面：连接你的仓库后，可以在页面上
增删订阅源、修改模型、调整每天运行时间，保存时直接提交到仓库。

启用方式：仓库 Settings → Pages → Source 选 **Deploy from a branch** →
Branch 选 `main` / `/docs` → Save，之后访问
`https://你的用户名.github.io/仓库名/` 即可。

使用说明：

- 页面需要一个 Fine-grained Token（仅授予本仓库的 Contents 读写权限），
  Token 只保存在你浏览器的 localStorage，不会写入仓库或发给第三方；
- 支持管理任意 fork：页面里填 `owner/repo` 即可配置对应的仓库，
  因此 fork 用户可以共用同一个页面地址配置自己的仓库；
- 全新类型的源（如 RSS）仍需新增适配器代码，页面表单暂不支持。
