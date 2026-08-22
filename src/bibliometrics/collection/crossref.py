"""Crossref REST API 采集。"""
from __future__ import annotations

import pandas as pd
import requests

from bibliometrics.collection.base import BaseCollector, UNIFIED_COLUMNS
from bibliometrics.config import get_settings


class CrossrefCollector(BaseCollector):
    def search(self, query: str, max_results: int = 50) -> pd.DataFrame:
        s = get_settings()
        r = requests.get(
            s.crossref_base_url,
            params={"query": query, "rows": max_results},
            timeout=s.request_timeout,
        )
        r.raise_for_status()
        items = r.json().get("message", {}).get("items", [])

        records = []
        for it in items:
            authors = ";".join(
                " ".join(filter(None, [a.get("given", ""), a.get("family", "")])).strip()
                for a in it.get("author", [])
                if a.get("given") or a.get("family")
            )
            year = None
            date_parts = it.get("issued", {}).get("date-parts", [[]])[0]
            if date_parts:
                year = date_parts[0]
            keywords = ";".join(it.get("subject", [])[:10])
            title = it.get("title", [""])[0] if it.get("title") else None
            journal = (it.get("container-title") or [None])[0]
            records.append(
                {
                    "title": title,
                    "authors": authors or None,
                    "year": year,
                    "journal": journal,
                    "keywords": keywords or None,
                    "citations": it.get("is-referenced-by-count", 0),
                    "doi": it.get("DOI"),
                    "abstract": None,
                    "affiliations": None,
                }
            )
        return self.normalize_columns(pd.DataFrame(records))
