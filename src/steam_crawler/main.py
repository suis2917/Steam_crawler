from __future__ import annotations

import argparse
import json
from pathlib import Path

from .config import CrawlConfig, normalize_keywords
from .keyword_loader import load_keywords_from_file
from .pipeline import run_crawl


def load_keywords(args: argparse.Namespace) -> list[str]:
    raw_keywords: list[str] = []
    if args.keyword:
        raw_keywords.append(args.keyword)
    if args.keywords:
        raw_keywords.extend(args.keywords)
    if args.keywords_file:
        file_path = Path(args.keywords_file)
        raw_keywords.extend(load_keywords_from_file(file_path))

    keywords = normalize_keywords(raw_keywords)
    if not keywords:
        raise SystemExit("At least one keyword must be provided by --keyword, --keywords, or --keywords-file.")
    return keywords


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Steam-only crawler MVP")
    parser.add_argument("--keyword", help="Single search keyword for Steam store search")
    parser.add_argument("--keywords", nargs="+", help="Multiple search keywords separated by spaces")
    parser.add_argument("--keywords-file", help="Keyword table file in .txt, .csv, .xlsx, or .xls format")
    parser.add_argument("--limit", type=int, default=5, help="Maximum number of apps to crawl")
    parser.add_argument("--reviews-per-app", type=int, default=50, help="Maximum reviews per app")
    parser.add_argument("--language", default="english", help="Review language, default is english")
    parser.add_argument("--review-filter", default="all", help="Steam review filter, default is all")
    parser.add_argument("--output-dir", default="output", help="Directory for exported files")
    parser.add_argument("--pause-seconds", type=float, default=1.0, help="Pause between HTTP requests")
    parser.add_argument("--proxy-url", default=None, help="Optional proxy URL, such as http://127.0.0.1:7890")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    keywords = load_keywords(args)
    config = CrawlConfig(
        keyword=keywords[0],
        app_limit=args.limit,
        reviews_per_app=args.reviews_per_app,
        language=args.language,
        review_filter=args.review_filter,
        output_dir=Path(args.output_dir),
        pause_seconds=args.pause_seconds,
        proxy_url=args.proxy_url,
        keywords_list=keywords,
    )
    summary = run_crawl(config)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
