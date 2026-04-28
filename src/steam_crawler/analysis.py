from __future__ import annotations

from collections import Counter
from typing import Iterable

import pandas as pd


STOP_WORDS = {
    "the",
    "and",
    "for",
    "that",
    "this",
    "with",
    "have",
    "game",
    "you",
    "your",
    "are",
    "was",
    "but",
    "not",
    "its",
    "they",
    "from",
    "just",
    "about",
    "very",
    "what",
    "will",
    "would",
    "there",
    "when",
}

POSITIVE_WORDS = {
    "good",
    "great",
    "excellent",
    "amazing",
    "fun",
    "interesting",
    "beautiful",
    "love",
    "liked",
    "enjoy",
    "immersive",
    "helpful",
    "authentic",
    "educational",
    "informative",
    "creative",
    "unique",
    "solid",
    "worth",
    "recommend",
}

NEGATIVE_WORDS = {
    "bad",
    "boring",
    "poor",
    "confusing",
    "repetitive",
    "bug",
    "bugs",
    "broken",
    "slow",
    "difficult",
    "hard",
    "worse",
    "worst",
    "shallow",
    "awkward",
    "issue",
    "issues",
    "problem",
    "problems",
    "disappointing",
}

TOPIC_RULES: dict[str, set[str]] = {
    "culture_authenticity": {
        "culture",
        "traditional",
        "authentic",
        "history",
        "concepts",
        "medicine",
        "tcm",
        "herb",
        "diagnosis",
    },
    "gameplay_design": {
        "gameplay",
        "mechanic",
        "mechanics",
        "play",
        "fun",
        "boring",
        "difficulty",
        "challenge",
        "simulator",
        "system",
    },
    "visual_audio": {
        "visual",
        "graphics",
        "art",
        "music",
        "sound",
        "design",
        "style",
        "interface",
        "ui",
    },
    "localization_language": {
        "translation",
        "english",
        "language",
        "localized",
        "localization",
        "subtitle",
        "text",
        "words",
    },
    "learning_education": {
        "learn",
        "learning",
        "educational",
        "education",
        "information",
        "informative",
        "knowledge",
        "teach",
    },
}


def tokenize(text: str) -> list[str]:
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in text)
    return [token for token in cleaned.split() if len(token) > 2 and token not in STOP_WORDS]


def top_keywords(texts: Iterable[str], limit: int = 20) -> list[dict[str, int]]:
    counter: Counter[str] = Counter()
    for text in texts:
        counter.update(tokenize(text))
    return [{"keyword": word, "count": count} for word, count in counter.most_common(limit)]


def classify_sentiment(text: str, voted_up: bool | None = None) -> tuple[str, int]:
    tokens = tokenize(text)
    positive_hits = sum(1 for token in tokens if token in POSITIVE_WORDS)
    negative_hits = sum(1 for token in tokens if token in NEGATIVE_WORDS)
    score = positive_hits - negative_hits

    if score > 0:
        return "positive", score
    if score < 0:
        return "negative", score
    if voted_up is True:
        return "positive", 0
    if voted_up is False:
        return "negative", 0
    return "neutral", 0


def detect_topics(text: str) -> list[str]:
    tokens = set(tokenize(text))
    matched_topics = [
        topic
        for topic, keywords in TOPIC_RULES.items()
        if tokens.intersection(keywords)
    ]
    return matched_topics or ["other"]


def annotate_reviews(reviews_df: pd.DataFrame) -> pd.DataFrame:
    if reviews_df.empty:
        return reviews_df

    annotated = reviews_df.copy()
    sentiments = annotated.apply(
        lambda row: classify_sentiment(row.get("review_text", ""), row.get("voted_up")),
        axis=1,
    )
    annotated["sentiment_label"] = sentiments.apply(lambda item: item[0])
    annotated["sentiment_score"] = sentiments.apply(lambda item: item[1])
    annotated["topic_tags"] = annotated["review_text"].fillna("").apply(detect_topics).apply(lambda tags: ", ".join(tags))
    annotated["primary_topic"] = annotated["topic_tags"].str.split(", ").str[0]
    return annotated


def summarize_topics(reviews_df: pd.DataFrame) -> list[dict[str, int]]:
    if reviews_df.empty or "topic_tags" not in reviews_df.columns:
        return []

    counter: Counter[str] = Counter()
    for tags in reviews_df["topic_tags"].fillna(""):
        for tag in [item.strip() for item in tags.split(",") if item.strip()]:
            counter[tag] += 1
    return [{"topic": topic, "count": count} for topic, count in counter.most_common()]


def summarize_sentiments(reviews_df: pd.DataFrame) -> list[dict[str, int]]:
    if reviews_df.empty or "sentiment_label" not in reviews_df.columns:
        return []
    counts = reviews_df["sentiment_label"].value_counts().to_dict()
    return [{"sentiment": label, "count": int(count)} for label, count in counts.items()]


def summarize_reviews(reviews_df: pd.DataFrame) -> dict:
    if reviews_df.empty:
        return {
            "review_count": 0,
            "positive_rate": 0.0,
            "top_keywords": [],
            "sentiment_distribution": [],
            "topic_distribution": [],
        }

    positive_rate = float(reviews_df["voted_up"].mean())
    return {
        "review_count": int(len(reviews_df)),
        "positive_rate": round(positive_rate, 4),
        "top_keywords": top_keywords(reviews_df["review_text"].fillna("").tolist()),
        "sentiment_distribution": summarize_sentiments(reviews_df),
        "topic_distribution": summarize_topics(reviews_df),
    }
