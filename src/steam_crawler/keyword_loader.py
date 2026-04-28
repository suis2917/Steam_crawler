from __future__ import annotations

from pathlib import Path

import pandas as pd


KEYWORD_COLUMN_CANDIDATES = [
    "keyword",
    "keywords",
    "关键词",
    "关键字",
    "query",
    "queries",
    "term",
    "search_term",
]


def _pick_keyword_column(columns: list[str]) -> str:
    normalized = {column.strip().lower(): column for column in columns}
    for candidate in KEYWORD_COLUMN_CANDIDATES:
        if candidate.lower() in normalized:
            return normalized[candidate.lower()]
    return columns[0]


def load_keywords_from_file(file_path: Path) -> list[str]:
    suffix = file_path.suffix.lower()
    if suffix == ".txt":
        return file_path.read_text(encoding="utf-8").splitlines()

    if suffix == ".csv":
        dataframe = pd.read_csv(file_path)
        if dataframe.empty:
            return []
        column = _pick_keyword_column(dataframe.columns.tolist())
        return dataframe[column].dropna().astype(str).tolist()

    if suffix in {".xlsx", ".xls"}:
        dataframe = pd.read_excel(file_path)
        if dataframe.empty:
            return []
        column = _pick_keyword_column(dataframe.columns.tolist())
        return dataframe[column].dropna().astype(str).tolist()

    raise ValueError(
        f"Unsupported keyword file format: {file_path.suffix}. Use .txt, .csv, .xlsx, or .xls."
    )
