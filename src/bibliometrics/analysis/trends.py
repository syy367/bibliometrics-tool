"""趋势分析：年度发文、关键词年度趋势。"""
from __future__ import annotations

import pandas as pd

from bibliometrics.cleaning.cleaner import parse_keywords


def publications_per_year(df: pd.DataFrame, min_year: int | None = None) -> pd.DataFrame:
    g = (
        df.dropna(subset=["year"])
        .groupby("year")
        .size()
        .reset_index(name="count")
        .sort_values("year")
    )
    if min_year is not None:
        g = g[g["year"] >= min_year]
    return g


def keyword_trend(df: pd.DataFrame, keyword: str, min_year: int | None = None) -> pd.DataFrame:
    sub = df.dropna(subset=["year"])
    years = [
        r["year"] for _, r in sub.iterrows() if keyword in parse_keywords(r["keywords"])
    ]
    s = pd.Series(years)
    if s.empty:
        return pd.DataFrame(columns=["year", "count"])
    g = s.value_counts().sort_index().reset_index()
    g.columns = ["year", "count"]
    if min_year is not None:
        g = g[g["year"] >= min_year]
    return g
