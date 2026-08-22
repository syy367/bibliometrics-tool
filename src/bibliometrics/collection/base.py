"""采集器基类：统一字段接口。"""
from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd

UNIFIED_COLUMNS = [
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


class BaseCollector(ABC):
    """所有数据源应继承并实现 search()，返回统一字段的 DataFrame。"""

    @abstractmethod
    def search(self, query: str, max_results: int = 50) -> pd.DataFrame:
        raise NotImplementedError

    @staticmethod
    def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
        for c in UNIFIED_COLUMNS:
            if c not in df.columns:
                df[c] = None
        return df[UNIFIED_COLUMNS]
