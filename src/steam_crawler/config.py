from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable


@dataclass(slots=True)
class CrawlConfig:
    keyword: str
    app_limit: int = 5
    reviews_per_app: int = 50
    review_filter: str = "all"
    language: str = "english"
    output_dir: Path = Path("output")
    request_timeout: float = 20.0
    pause_seconds: float = 1.0
    proxy_url: str | None = None
    keywords_list: list[str] = field(default_factory=list)

    @property
    def keywords(self) -> list[str]:
        return normalize_keywords(self.keywords_list or [self.keyword])


def normalize_keywords(values: Iterable[str]) -> list[str]:
    normalized: list[str] = []
    seen: set[str] = set()
    for value in values:
        keyword = value.strip()
        if not keyword:
            continue
        lower_keyword = keyword.lower()
        if lower_keyword in seen:
            continue
        seen.add(lower_keyword)
        normalized.append(keyword)
    return normalized
