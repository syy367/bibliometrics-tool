"""作者 / 机构合作分析。"""
from __future__ import annotations

from collections import Counter

import pandas as pd

from bibliometrics.cleaning.cleaner import normalize_authors, parse_affiliations


def top_authors(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    counter = Counter(a for auth in df["authors"].apply(normalize_authors) for a in auth)
    return pd.DataFrame(counter.most_common(top_n), columns=["author", "papers"])


def top_affiliations(df: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    counter = Counter(
        a for affs in df["affiliations"].apply(parse_affiliations) for a in affs
    )
    return pd.DataFrame(counter.most_common(top_n), columns=["affiliation", "papers"])
