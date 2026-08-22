"""网络构建：由共现/合作数据生成 NetworkX 图。"""
from __future__ import annotations

import networkx as nx
import pandas as pd

from bibliometrics.analysis.cooccurrence import cooccurrence_matrix


def graph_from_matrix(mat: pd.DataFrame, threshold: int = 1) -> nx.Graph:
    """由共现矩阵构建网络，仅保留共现次数 >= threshold 的边。"""
    vocab = list(mat.index)
    g = nx.Graph()
    for kw in vocab:
        g.add_node(kw)
    for i, a in enumerate(vocab):
        for j, b in enumerate(vocab):
            if j > i and int(mat.iloc[i, j]) >= threshold:
                g.add_edge(a, b, weight=int(mat.iloc[i, j]))
    return g


def cooccurrence_graph(df: pd.DataFrame, threshold: int = 2) -> nx.Graph:
    """关键词共现网络，仅保留共现次数 >= threshold 的边。"""
    return graph_from_matrix(cooccurrence_matrix(df), threshold)
