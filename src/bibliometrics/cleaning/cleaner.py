"""数据清洗：字段标准化、年份校正、缺失处理、去重。"""
from __future__ import annotations

import re

import pandas as pd


def _split_multi(value, sep: str = ";") -> list[str]:
    """按分隔符拆分并剔除空白项。"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    return [v.strip() for v in str(value).split(sep) if v.strip()]


def _normalize_multi(value, sep: str = ";") -> str:
    """拆分 -> 去重（保序、大小写不敏感）-> 重新拼接。"""
    items = _split_multi(value, sep)
    seen: set[str] = set()
    out: list[str] = []
    for it in items:
        key = it.lower()
        if key not in seen:
            seen.add(key)
            out.append(it)
    return ";".join(out)


def normalize_authors(value) -> list[str]:
    return _split_multi(value, ";") or _split_multi(value, ",")


def parse_keywords(value) -> list[str]:
    return _split_multi(value, ";")


def parse_affiliations(value) -> list[str]:
    return _split_multi(value, ";")


def standardize_year(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    m = re.search(r"(?:19|20)\d{2}", str(value))
    return int(m.group(0)) if m else None


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """对原始文献 DataFrame 做统一清洗，返回字段标准化的新 DataFrame。"""
    df = df.copy()
    required = [
        "title",
        "authors",
        "year",
        "journal",
        "keywords",
        "citations",
        "doi",
        "abstract",
        "affiliations",
    ]
    for col in required:
        if col not in df.columns:
            df[col] = None

    # 文本字段清洗后可能为 pd.NA，统一转为空字符串以便存储/序列化
    df["title"] = df["title"].astype("string").str.strip().fillna("")
    df["journal"] = df["journal"].astype("string").str.strip().fillna("")
    df["doi"] = df["doi"].astype("string").str.strip().fillna("")
    df["abstract"] = df["abstract"].astype("string").str.strip().fillna("")

    df["authors"] = df["authors"].apply(lambda v: _normalize_multi(v, ";"))
    df["keywords"] = df["keywords"].apply(lambda v: _normalize_multi(v, ";"))
    df["affiliations"] = df["affiliations"].apply(lambda v: _normalize_multi(v, ";"))

    df["year"] = df["year"].apply(standardize_year)
    df["citations"] = pd.to_numeric(df["citations"], errors="coerce").fillna(0).astype(int)

    df = df.dropna(subset=["title"])
    df = df.drop_duplicates(subset=["title"]).reset_index(drop=True)
    return df
