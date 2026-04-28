from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .config import CrawlConfig, normalize_keywords
from .pipeline import run_crawl


app = FastAPI(title="Steam Crawler Service", version="0.1.0")


class CrawlRequest(BaseModel):
    keyword: str | None = Field(default=None, description="Single Steam search keyword")
    keywords: list[str] | None = Field(default=None, description="Multiple Steam search keywords")
    app_limit: int = Field(default=5, ge=1, le=20)
    reviews_per_app: int = Field(default=50, ge=1, le=200)
    language: str = Field(default="english")
    review_filter: str = Field(default="all")
    output_dir: str = Field(default="output")
    pause_seconds: float = Field(default=1.0, ge=0.0, le=10.0)
    proxy_url: str | None = Field(default=None)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/crawl")
def crawl(request: CrawlRequest) -> dict:
    keywords = normalize_keywords([request.keyword or "", *(request.keywords or [])])
    if not keywords:
        raise HTTPException(status_code=400, detail="At least one keyword must be provided.")
    config = CrawlConfig(
        keyword=keywords[0],
        app_limit=request.app_limit,
        reviews_per_app=request.reviews_per_app,
        language=request.language,
        review_filter=request.review_filter,
        output_dir=Path(request.output_dir),
        pause_seconds=request.pause_seconds,
        proxy_url=request.proxy_url,
        keywords_list=keywords,
    )
    return run_crawl(config)
