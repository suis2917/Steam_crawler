from __future__ import annotations

import time
from typing import Any

import httpx

from .models import SteamApp, SteamReview, unix_to_iso, utc_now_iso


class SteamClient:
    def __init__(
        self,
        timeout: float = 20.0,
        pause_seconds: float = 1.0,
        proxy_url: str | None = None,
    ) -> None:
        self.pause_seconds = pause_seconds
        transport = None
        if proxy_url:
            transport = httpx.HTTPTransport(proxy=proxy_url)
        self.client = httpx.Client(
            transport=transport,
            timeout=timeout,
            trust_env=False,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                )
            },
        )

    def close(self) -> None:
        self.client.close()

    def search_apps(self, keyword: str, limit: int = 5) -> list[dict[str, Any]]:
        response = self.client.get(
            "https://store.steampowered.com/api/storesearch/",
            params={"term": keyword, "l": "english", "cc": "US"},
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        return items[:limit]

    def fetch_app_details(self, app_id: int, keyword: str) -> SteamApp | None:
        response = self.client.get(
            "https://store.steampowered.com/api/appdetails",
            params={"appids": app_id, "l": "english", "cc": "US"},
        )
        response.raise_for_status()
        payload = response.json().get(str(app_id), {})
        if not payload.get("success"):
            return None

        data = payload.get("data", {})
        genres = ", ".join(item["description"] for item in data.get("genres", []))
        categories = ", ".join(item["description"] for item in data.get("categories", []))
        release_info = data.get("release_date", {})
        ratings = data.get("recommendations", {})
        app = SteamApp(
            app_id=app_id,
            name=data.get("name", ""),
            type=data.get("type", ""),
            short_description=data.get("short_description", ""),
            genres=genres,
            categories=categories,
            release_date=release_info.get("date", ""),
            coming_soon=bool(release_info.get("coming_soon", False)),
            supported_languages=data.get("supported_languages", ""),
            review_summary=data.get("detailed_description", "")[:200],
            review_score=None,
            positive=ratings.get("total"),
            negative=None,
            store_url=f"https://store.steampowered.com/app/{app_id}/",
            source_keyword=keyword,
            crawled_at=utc_now_iso(),
        )
        time.sleep(self.pause_seconds)
        return app

    def fetch_reviews(
        self,
        app_id: int,
        app_name: str,
        keyword: str,
        num_per_page: int = 100,
        max_reviews: int = 50,
        language: str = "english",
        review_filter: str = "all",
    ) -> list[SteamReview]:
        cursor = "*"
        collected: list[SteamReview] = []

        while len(collected) < max_reviews:
            response = self.client.get(
                f"https://store.steampowered.com/appreviews/{app_id}",
                params={
                    "json": 1,
                    "filter": review_filter,
                    "language": language,
                    "day_range": 3650,
                    "review_type": "all",
                    "purchase_type": "all",
                    "num_per_page": min(num_per_page, max_reviews - len(collected)),
                    "cursor": cursor,
                },
            )
            response.raise_for_status()
            payload = response.json()
            reviews = payload.get("reviews", [])
            if not reviews:
                break

            for item in reviews:
                collected.append(
                    SteamReview(
                        app_id=app_id,
                        app_name=app_name,
                        review_id=str(item.get("recommendationid", "")),
                        language=item.get("language", ""),
                        review_text=item.get("review", ""),
                        created_at=unix_to_iso(item.get("timestamp_created")),
                        updated_at=unix_to_iso(item.get("timestamp_updated")),
                        voted_up=bool(item.get("voted_up", False)),
                        votes_up=int(item.get("votes_up", 0)),
                        votes_funny=int(item.get("votes_funny", 0)),
                        weighted_vote_score=float(item.get("weighted_vote_score", 0.0)),
                        comment_count=int(item.get("comment_count", 0)),
                        steam_purchase=bool(item.get("steam_purchase", False)),
                        received_for_free=bool(item.get("received_for_free", False)),
                        author_playtime_hours=round(
                            float(item.get("author", {}).get("playtime_forever", 0)) / 60.0,
                            2,
                        ),
                        review_url=(
                            f"https://steamcommunity.com/profiles/"
                            f"{item.get('author', {}).get('steamid', '')}/recommended/{app_id}/"
                        ),
                        source_keyword=keyword,
                        crawled_at=utc_now_iso(),
                    )
                )
                if len(collected) >= max_reviews:
                    break

            cursor = payload.get("cursor", "")
            if not cursor:
                break
            time.sleep(self.pause_seconds)

        return collected
