"""清洗模块单元测试。"""
from __future__ import annotations

import pandas as pd

from bibliometrics.cleaning.cleaner import clean_dataframe, parse_keywords


def test_parse_keywords():
    assert parse_keywords("A;B;A") == ["A", "B", "A"]


def test_clean_dataframe_dedup_and_year():
    df = pd.DataFrame(
        {
            "title": ["T1", "T1", "T2"],
            "authors": ["a; b", "a;b", "c"],
            "year": ["2020", "2020", "abc2021x"],
            "journal": ["J", "J", "J2"],
            "keywords": ["x; y; x", "x;y", "z"],
            "citations": ["5", "5", "3"],
            "doi": ["d1", "d1", "d2"],
            "affiliations": [None, None, None],
        }
    )
    out = clean_dataframe(df)
    assert len(out) == 2  # 按 title 去重
    assert out.loc[out["title"] == "T2", "year"].iloc[0] == 2021
    assert out.loc[out["title"] == "T1", "keywords"].iloc[0] == "x;y"
