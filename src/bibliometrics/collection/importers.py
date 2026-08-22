"""PubMed / WOS / Scopus / CNKI 导出 CSV 导入并映射为统一字段。"""
from __future__ import annotations

import pandas as pd

from bibliometrics.cleaning.cleaner import standardize_year
from bibliometrics.collection.base import UNIFIED_COLUMNS

# 统一字段 -> 常见导出列名（大小写不敏感匹配）
COLUMN_ALIASES = {
    "title": ["title", "题名", "article title", "ti", "article title"],
    "authors": ["authors", "author", "作者", "au", "authors_full",
                "author information", "authors full names"],
    "year": ["year", "出版年", "py", "publication year", "publication date"],
    "journal": ["journal", "来源", "so", "source title", "journal name",
                "journal abbreviation"],
    "keywords": ["keywords", "关键词", "de", "author keywords", "keywords plus"],
    "citations": ["citations", "被引次数", "tc", "times cited"],
    "doi": ["doi", "dx"],
    "abstract": ["abstract", "摘要", "ab"],
    "affiliations": ["affiliations", "机构", "c1", "author address"],
}


def _resolve_columns(df: pd.DataFrame) -> dict:
    lower_map = {c.lower().strip(): c for c in df.columns}
    mapping = {}
    for std, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lower_map:
                mapping[std] = lower_map[alias]
                break
    return mapping


def import_csv(path) -> pd.DataFrame:
    """导入文献导出 CSV 并映射为统一字段（缺字段补 None）。

    支持 PubMed / WOS / Scopus / CNKI 导出的 CSV；年份列会被标准化为 4 位整数。
    """
    df = pd.read_csv(path)
    mapping = _resolve_columns(df)
    out = pd.DataFrame()
    for std, src in mapping.items():
        out[std] = df[src]
    if "year" in out.columns:
        out["year"] = out["year"].apply(standardize_year)
    for c in UNIFIED_COLUMNS:
        if c not in out.columns:
            out[c] = None
    return out[UNIFIED_COLUMNS]
