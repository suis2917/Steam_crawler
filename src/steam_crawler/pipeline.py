from __future__ import annotations

import pandas as pd

from .analysis import annotate_reviews, summarize_reviews
from .cleaner import clean_apps, clean_reviews
from .config import CrawlConfig
from .exporter import ensure_output_dir, export_dataframe, export_summary
from .steam_client import SteamClient


def _export_snapshot(
    config: CrawlConfig,
    output_dir,
    apps_records: list[dict],
    review_records: list[dict],
    keyword_summaries: list[dict],
    status: str,
    interrupted_keyword: str | None = None,
) -> dict:
    raw_apps_df = pd.DataFrame(apps_records)
    raw_reviews_df = pd.DataFrame(review_records)
    clean_apps_df = clean_apps(raw_apps_df)
    clean_reviews_df = clean_reviews(raw_reviews_df)
    analyzed_reviews_df = annotate_reviews(clean_reviews_df)

    export_dataframe(raw_apps_df, output_dir, "apps_raw")
    export_dataframe(raw_reviews_df, output_dir, "reviews_raw")
    export_dataframe(clean_apps_df, output_dir, "apps_clean")
    export_dataframe(analyzed_reviews_df, output_dir, "reviews_clean")

    summary = _build_summary(config, clean_apps_df, analyzed_reviews_df, keyword_summaries)
    summary["status"] = status
    if interrupted_keyword:
        summary["interrupted_keyword"] = interrupted_keyword
    export_summary(summary, output_dir)
    return summary


def _build_summary(
    config: CrawlConfig,
    clean_apps_df: pd.DataFrame,
    clean_reviews_df: pd.DataFrame,
    keyword_summaries: list[dict],
) -> dict:
    return {
        "config": {
            "keywords": config.keywords,
            "app_limit": config.app_limit,
            "reviews_per_app": config.reviews_per_app,
            "language": config.language,
            "review_filter": config.review_filter,
        },
        "apps_collected": int(len(clean_apps_df)),
        "reviews_collected": int(len(clean_reviews_df)),
        "keywords_summary": keyword_summaries,
        "review_summary": summarize_reviews(clean_reviews_df),
    }


def run_crawl(config: CrawlConfig) -> dict:
    output_dir = ensure_output_dir(config.output_dir)
    client = SteamClient(
        timeout=config.request_timeout,
        pause_seconds=config.pause_seconds,
        proxy_url=config.proxy_url,
    )
    apps_records: list[dict] = []
    review_records: list[dict] = []
    keyword_summaries: list[dict] = []
    interrupted = False
    interrupted_keyword: str | None = None

    try:
        for keyword in config.keywords:
            apps_before = len(apps_records)
            reviews_before = len(review_records)
            try:
                search_results = client.search_apps(keyword, config.app_limit)
                for item in search_results:
                    app_id = int(item["id"])
                    app = client.fetch_app_details(app_id, keyword)
                    if app is None:
                        continue
                    apps_records.append(app.to_dict())

                    reviews = client.fetch_reviews(
                        app_id=app.app_id,
                        app_name=app.name,
                        keyword=keyword,
                        max_reviews=config.reviews_per_app,
                        language=config.language,
                        review_filter=config.review_filter,
                    )
                    review_records.extend(review.to_dict() for review in reviews)
                keyword_summaries.append(
                    {
                        "keyword": keyword,
                        "apps_collected": len(apps_records) - apps_before,
                        "reviews_collected": len(review_records) - reviews_before,
                        "status": "completed",
                    }
                )
                _export_snapshot(
                    config=config,
                    output_dir=output_dir,
                    apps_records=apps_records,
                    review_records=review_records,
                    keyword_summaries=keyword_summaries,
                    status="running",
                )
            except KeyboardInterrupt:
                interrupted = True
                interrupted_keyword = keyword
                keyword_summaries.append(
                    {
                        "keyword": keyword,
                        "apps_collected": len(apps_records) - apps_before,
                        "reviews_collected": len(review_records) - reviews_before,
                        "status": "interrupted",
                    }
                )
                break
    finally:
        client.close()

    summary = _export_snapshot(
        config=config,
        output_dir=output_dir,
        apps_records=apps_records,
        review_records=review_records,
        keyword_summaries=keyword_summaries,
        status="interrupted" if interrupted else "completed",
        interrupted_keyword=interrupted_keyword,
    )
    return summary
