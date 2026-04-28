from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass(slots=True)
class SteamApp:
    app_id: int
    name: str
    type: str
    short_description: str
    genres: str
    categories: str
    release_date: str
    coming_soon: bool
    supported_languages: str
    review_summary: str
    review_score: int | None
    positive: int | None
    negative: int | None
    store_url: str
    source_keyword: str
    crawled_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SteamReview:
    app_id: int
    app_name: str
    review_id: str
    language: str
    review_text: str
    created_at: str
    updated_at: str
    voted_up: bool
    votes_up: int
    votes_funny: int
    weighted_vote_score: float
    comment_count: int
    steam_purchase: bool
    received_for_free: bool
    author_playtime_hours: float
    review_url: str
    source_keyword: str
    crawled_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def utc_now_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def unix_to_iso(timestamp: int | str | None) -> str:
    if not timestamp:
        return ""
    return datetime.fromtimestamp(int(timestamp), tz=timezone.utc).replace(microsecond=0).isoformat()
