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

1. 仓库 public / private 均可（Secrets 在两种设置下都不会泄露）；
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

**在线入口：<https://ksksks000.github.io/ai-daily-digest/>**

### 首次启用（一次性）

1. 仓库 → **Settings → Pages** → Build and deployment 里 **Source** 选
   `Deploy from a branch`；
2. Branch 选 `main`，文件夹选 **`/docs`** → Save；
3. 等一两分钟构建完成，访问 `https://你的用户名.github.io/仓库名/`。

### 使用步骤

1. 生成一个 Fine-grained Token：Settings → Developer settings → Fine-grained tokens →
   Repository access 选「仅此仓库」，Repository permissions 里把
   **Contents** 设为 **Read and write**（漏勾会在保存时报 403）；
   如果要在页面上修改运行时间，还需把 **Workflows** 也设为
   **Read and write**——修改 `.github/workflows/` 下的文件需要这一权限，
   缺失时表现为：配置保存成功、但时间修改报 403；
2. 打开配置页，填写 `owner/repo` 和 Token，点「连接并读取配置」；
3. 页面上增删订阅源、改模型、调运行时间（北京时间，自动换算 cron），
   点「保存全部」即提交到仓库，下一次运行生效。

### 当前限制

- **模型列表不会自动获取**：页面没有你的 LLM key，不会去拉取
  OpenCode/其他服务商的可用模型列表。换新模型时需要手动填写准确
  的模型 ID（可在服务商文档或 `/v1/models` 接口里查），config 里没有的
  模型直接填 ID 即可用，填错会在运行日志里报错；
- **全新类型的源需要写代码**：页面只支持 GitHub 仓库和 npm 包两种
  已有适配器；RSS、官网抓取等新类型仍需在 `sources/` 里新增适配器；
- **密钥不在页面管理**：LLM key、飞书 Webhook 仍然走 GitHub Secrets，
  页面只用 GitHub Token 读写配置文件，碰不到任何 LLM/推送凭据；
- **定时任务休眠**：仓库 60 天没有任何 commit 后，GitHub 会自动停掉
  计划任务，届时在页面里随便保存一次配置（或手动重跑）即可恢复；
- **cron 有延迟**：GitHub 定时触发可能有几分钟到半小时的误差。
