"""信息源适配器注册表。新信息源写一个类、注册进来即可。"""

from sources.github_commits import GitHubCommitsSource
from sources.npm_versions import NpmVersionsSource

_REGISTRY = {
    "github_commits": GitHubCommitsSource,
    "npm_versions": NpmVersionsSource,
}


def build_source(source_config):
    source_type = source_config["type"]
    if source_type not in _REGISTRY:
        raise ValueError(f"unknown source type: {source_type}")
    return _REGISTRY[source_type](source_config)
