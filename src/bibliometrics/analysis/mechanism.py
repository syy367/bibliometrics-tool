"""机制词提取：基于内置词典，从标题 + 摘要中识别生物学机制概念。

词典结构：{标准显示名: [匹配模式, ...]}，匹配为大小写不敏感的子串匹配。
提取结果为标准显示名（去重、按词典顺序），便于后续共现统计与网络图节点命名。
"""
from __future__ import annotations

import re

import pandas as pd

from bibliometrics.analysis.cooccurrence import cooccurrence_matrix_from_docs
from bibliometrics.cleaning.cleaner import parse_keywords

# 机制词词典（可按课题需要增删；后续可迁移至配置文件）
MECHANISM_TERMS: dict[str, list[str]] = {
    # ---- 细胞过程 / 细胞死亡 ----
    "Apoptosis": ["apoptosis", "apoptotic", "programmed cell death"],
    "Autophagy": ["autophagy", "autophagic"],
    "Pyroptosis": ["pyroptosis", "pyroptotic"],
    "Ferroptosis": ["ferroptosis", "ferroptotic"],
    "Necroptosis": ["necroptosis"],
    "Senescence": ["senescence", "senescent"],
    "Proliferation": ["proliferation", "proliferative"],
    "Migration": ["migration"],
    "EMT": ["epithelial-mesenchymal transition", "epithelial to mesenchymal transition"],
    "ER Stress": ["endoplasmic reticulum stress", "er stress", "unfolded protein response"],
    # ---- 氧化应激 ----
    "Oxidative Stress": ["oxidative stress"],
    "Reactive Oxygen Species": ["reactive oxygen species", "ros"],
    "Mitochondrial Dysfunction": ["mitochondrial dysfunction", "mitochondrial damage"],
    "Nrf2": ["nrf2"],
    "Lipid Peroxidation": ["lipid peroxidation"],
    # ---- 炎症 ----
    "Inflammation": ["inflammation", "inflammatory"],
    "NF-kB": ["nf-kb", "nfkb", "nf-kappab", "nf-κb"],
    "Cytokine": ["cytokine"],
    "Chemokine": ["chemokine"],
    "Macrophage": ["macrophage"],
    "NLRP3 Inflammasome": ["nlrp3", "inflammasome"],
    "IL-1beta": ["il-1beta", "il-1β", "interleukin-1beta"],
    "TNF-alpha": ["tnf-alpha", "tnf-α", "tumor necrosis factor"],
    # ---- 纤维化 ----
    "Fibrosis": ["fibrosis", "fibrotic"],
    "Extracellular Matrix": ["extracellular matrix", "ecm"],
    "TGF-beta": ["tgf-beta", "tgf-β", "transforming growth factor-beta"],
    "Smad": ["smad"],
    "Collagen": ["collagen"],
    "Myofibroblast": ["myofibroblast"],
    # ---- 信号通路 ----
    "PI3K/AKT": ["pi3k/akt", "pi3k", "phosphatidylinositol 3-kinase"],
    "AMPK": ["ampk"],
    "MAPK": ["mapk", "erk", "jnk", "p38"],
    "Wnt/beta-catenin": ["wnt", "beta-catenin", "β-catenin"],
    "Notch": ["notch"],
    "Hedgehog": ["hedgehog"],
    "JAK/STAT": ["jak/stat", "jak-stat"],
    "mTOR": ["mtor"],
    "p53": ["p53"],
    "VEGF": ["vegf"],
    # ---- 肾脏 / 足细胞 ----
    "Podocyte": ["podocyte", "podocyte injury"],
    "Glomerular": ["glomerular", "glomerulus", "glomerulosclerosis"],
    "Mesangial": ["mesangial", "mesangium"],
    "Tubulointerstitial": ["tubulointerstitial", "tubular"],
    "Albuminuria": ["albuminuria", "proteinuria"],
    "Slit Diaphragm": ["slit diaphragm"],
    "Nephrin": ["nephrin"],
    "Podocin": ["podocin"],
}

# 预编译匹配表达式（\b 词边界 + 忽略大小写）
_COMPILED: list[tuple[str, re.Pattern]] = [
    (name, re.compile(rf"\b{re.escape(pat)}\b", re.IGNORECASE))
    for name, patterns in MECHANISM_TERMS.items()
    for pat in patterns
]


def extract_mechanism_terms(text) -> list[str]:
    """从单个文本（标题/摘要）中提取命中的机制词标准名，按词典顺序去重。"""
    if text is None or (isinstance(text, float) and pd.isna(text)):
        return []
    t = str(text)
    found: list[str] = []
    for name, pattern in _COMPILED:
        if pattern.search(t) and name not in found:
            found.append(name)
    return found


def add_mechanism_terms(df: pd.DataFrame) -> pd.DataFrame:
    """为文献 DataFrame 新增 mechanism_terms 列（分号分隔），来源 = 标题 + 摘要。"""
    df = df.copy()
    df["mechanism_terms"] = df.apply(
        lambda r: ";".join(
            extract_mechanism_terms(f"{r.get('title') or ''} {r.get('abstract') or ''}")
        ),
        axis=1,
    )
    return df


def mechanism_cooccurrence(df: pd.DataFrame) -> pd.DataFrame:
    """基于提取的机制词构建共现矩阵（对称，值=共现次数）。"""
    return cooccurrence_matrix_from_docs(df["mechanism_terms"].apply(parse_keywords))
