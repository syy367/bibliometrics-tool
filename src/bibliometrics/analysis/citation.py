"""被引分析：高被引、被引年代分布、h 指数。"""
from __future__ import annotations

import pandas as pd


def top_cited(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    cols = [c for c in ["title", "year", "journal", "citations"] if c in df.columns]
    return df.sort_values("citations", ascending=False).head(top_n)[cols]


def citations_by_year(df: pd.DataFrame) -> pd.DataFrame:
    sub = df.dropna(subset=["year"])
    return (
        sub.groupby("year")["citations"].sum().reset_index().sort_values("year")
    )


def h_index(df: pd.DataFrame) -> int:
    cites = sorted(df["citations"].dropna().tolist(), reverse=True)
    h = 0
    for i, c in enumerate(cites, start=1):
        if c >= i:
            h = i
        else:
            break
    return h
