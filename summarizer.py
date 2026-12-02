"""调用 LLM 把原始更新信息整理成口语化的中文日报。"""

import os

import requests

DEFAULT_PROMPT = """你是一个 AI 工具情报编辑。下面是过去 24 小时内，我关注的几个 AI 编程工具
（pi agent、DeepSeek Harness、Claude Code、Codex 等）的原始更新信息。

请整理成一份中文日报。输出会放进飞书消息卡片里用 Markdown 渲染，排版规则必须严格遵守：

## 结构与风格
1. 第一行用 "> " 开头写一句总览：今天最重要的一件事是什么（没有就写"今天整体比较平静"）；
2. 每个有内容的工具一个 `## 工具名` 小节，标题行用一句简短概括说明这次改了什么，让人不看正文也知道发生了什么，例如 `## pi agent：缓存表补上 rows() 读取能力`；
3. 每个工具下最多 3 条，用 `- ` 短条目，每条格式：`**变化主题**：一两句说明`，涉及代码的地方用反引号写清楚标识符（如 `CachedRead.rows()`），重点讲"用户能感知到什么"和"为什么值得关注"；
4. 纯文档同步、测试补齐、chore 这类噪音，合并成一条收尾，用"用户感知不强，这里合并略过"的说法一笔带过，不要展开；
5. 没有值得说的工具，直接省略该小节，不用提"没有更新"；

## 语气与长度
5. 口语化，像懂行朋友帮你划重点，不要客服腔；
6. 全文控制在 500 字以内，宁缺毋滥；宁可少说，不要写成汇报稿；
7. 相似的多个 commit 合并成一条讲；typo/chore/CI/纯文档同步这类直接忽略；
8. 只根据提供的信息写，不编造；不确定就说"看起来是"。

原始更新信息如下：
{raw_updates}
"""


def summarize(raw_updates, summarizer_config):
    base_url_env = summarizer_config.get("base_url_env", "")
    api_key_env = summarizer_config.get("api_key_env", "OPENAI_API_KEY")

    api_key = os.environ.get(api_key_env)
    if not api_key:
        raise RuntimeError(f"environment variable {api_key_env} is not set")

    base_url = os.environ.get(base_url_env, "https://api.openai.com/v1") if base_url_env else "https://api.openai.com/v1"
    base_url = base_url.rstrip("/")

    prompt = DEFAULT_PROMPT.format(raw_updates=_format_updates(raw_updates))

    headers = {"Authorization": f"Bearer {api_key}"}
    # OpenCode Go 要求每个会话带稳定的 x-opencode-session 标识
    session_id = os.environ.get("OPENCODE_SESSION_ID", "ses_ai-daily-digest")
    if session_id:
        headers["x-opencode-session"] = session_id

    resp = requests.post(
        f"{base_url}/chat/completions",
        headers=headers,
        json={
            "model": summarizer_config.get("model", "deepseek-chat"),
            "temperature": summarizer_config.get("temperature", 0.3),
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=120,
    )
    if resp.status_code != 200:
        raise RuntimeError(
            f"LLM API error {resp.status_code} for model '{summarizer_config.get('model')}': {resp.text[:1000]}"
        )
    return resp.json()["choices"][0]["message"]["content"]


def _format_updates(raw_updates):
    lines = []
    for item in raw_updates:
        lines.append(f"【{item['source']}】{item['title']}")
        detail = (item.get("detail") or "").strip()
        if detail and detail != item["title"].split(": ")[-1]:
            lines.append(f"  详情: {detail}")
        lines.append(f"  链接: {item['url']}")
    return "\n".join(lines)
