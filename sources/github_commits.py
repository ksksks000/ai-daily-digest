"""监控 GitHub 仓库过去一段时间的新 commits，输出统一格式的更新条目。"""

import os

import requests

GITHUB_API = "https://api.github.com"


class GitHubCommitsSource:
    def __init__(self, source_config):
        self.repos = source_config["repos"]
        self.token = os.environ.get("GITHUB_TOKEN")  # 可选，配了能提高速率限制

    def _headers(self):
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def fetch(self, since):
        updates = []
        for repo in self.repos:
            url = f"{GITHUB_API}/repos/{repo}/commits"
            params = {"since": since, "per_page": 30}
            resp = requests.get(url, headers=self._headers(), params=params, timeout=30)
            resp.raise_for_status()
            for commit in resp.json():
                message = commit["commit"]["message"].split("\n")[0]
                sha = commit["sha"][:7]
                updates.append(
                    {
                        "source": repo,
                        "title": f"{repo} 新提交 {sha}: {message}",
                        "detail": commit["commit"]["message"],
                        "url": commit["html_url"],
                    }
                )
        return updates
