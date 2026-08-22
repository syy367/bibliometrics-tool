"""关键词共现分析。"""
from __future__ import annotations

from collections import Counter
from itertools import combinations

import pandas as pd

from bibliometrics.cleaning.cleaner import parse_keywords


def cooccurrence_matrix_from_docs(docs) -> pd.DataFrame:
    """由「每篇文献的词列表」构建共现矩阵（对称，值=共现次数）。"""
    vocab = sorted({kw for kws in docs for kw in kws})
    idx = {kw: i for i, kw in enumerate(vocab)}
    n = len(vocab)
    mat = [[0] * n for _ in range(n)]
    for kws in docs:
        for a, b in combinations(sorted(set(kws)), 2):
            i, j = idx[a], idx[b]
            mat[i][j] += 1
            mat[j][i] += 1
    return pd.DataFrame(mat, index=vocab, columns=vocab)


def cooccurrence_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """构建关键词共现矩阵（对称，值=共现次数）。"""
    return cooccurrence_matrix_from_docs(df["keywords"].apply(parse_keywords))


def top_keywords(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    counter = Counter(kw for kws in df["keywords"].apply(parse_keywords) for kw in kws)
    return pd.DataFrame(counter.most_common(top_n), columns=["keyword", "count"])
