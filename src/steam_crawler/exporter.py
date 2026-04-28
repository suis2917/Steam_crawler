from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def ensure_output_dir(output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def export_dataframe(df: pd.DataFrame, output_dir: Path, file_stem: str) -> None:
    csv_path = output_dir / f"{file_stem}.csv"
    xlsx_path = output_dir / f"{file_stem}.xlsx"
    df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    df.to_excel(xlsx_path, index=False)


def export_summary(summary: dict, output_dir: Path, file_name: str = "summary.json") -> None:
    summary_path = output_dir / file_name
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
