from __future__ import annotations

import pandas as pd


def clean_apps(apps_df: pd.DataFrame) -> pd.DataFrame:
    if apps_df.empty:
        return apps_df

    cleaned = apps_df.drop_duplicates(subset=["app_id"]).copy()
    cleaned["name"] = cleaned["name"].fillna("").str.strip()
    cleaned["short_description"] = cleaned["short_description"].fillna("").str.replace(r"\s+", " ", regex=True)
    return cleaned.sort_values(by=["name", "app_id"]).reset_index(drop=True)


def clean_reviews(reviews_df: pd.DataFrame) -> pd.DataFrame:
    if reviews_df.empty:
        return reviews_df

    cleaned = reviews_df.drop_duplicates(subset=["review_id"]).copy()
    cleaned["review_text"] = cleaned["review_text"].fillna("").str.replace(r"\s+", " ", regex=True).str.strip()
    cleaned = cleaned[cleaned["review_text"].astype(bool)]
    return cleaned.sort_values(by=["app_id", "created_at"]).reset_index(drop=True)
