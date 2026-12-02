"""监控 npm 包的新版本发布，stateless 方式：看过去 24 小时内发布的版本。"""

from datetime import datetime, timedelta, timezone

import requests

REGISTRY = "https://registry.npmjs.org"


class NpmVersionsSource:
    def __init__(self, source_config):
        self.packages = source_config["packages"]

    def fetch(self, since):
        updates = []
        cutoff = datetime.now(timezone.utc) - timedelta(days=1)
        for package in self.packages:
            url = f"{REGISTRY}/{package}"
            resp = requests.get(url, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            for version, meta in data.get("time", {}).items():
                if version in ("created", "modified"):
                    continue
                published = datetime.fromisoformat(meta)
                if published >= cutoff:
                    updates.append(
                        {
                            "source": package,
                            "title": f"npm 包 {package} 发布新版本 {version}",
                            "detail": f"版本 {version} 于 {meta} 发布，最新标签: {data.get('dist-tags', {}).get('latest')}",
                            "url": f"https://www.npmjs.com/package/{package}",
                        }
                    )
        return updates
