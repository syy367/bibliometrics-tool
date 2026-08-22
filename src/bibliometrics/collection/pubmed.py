"""PubMed E-utilities 采集（esearch + efetch）。"""
from __future__ import annotations

import pandas as pd
import requests

from bibliometrics.collection.base import BaseCollector, UNIFIED_COLUMNS
from bibliometrics.config import get_settings


class PubMedCollector(BaseCollector):
    def search(self, query: str, max_results: int = 50) -> pd.DataFrame:
        s = get_settings()
        base = s.pubmed_base_url.rstrip("/")
        common = {
            "db": "pubmed",
            "tool": s.pubmed_tool,
            "email": s.pubmed_email,
        }
        if s.pubmed_api_key:
            common["api_key"] = s.pubmed_api_key

        # 1) esearch 获取 PMID 列表
        es = requests.get(
            f"{base}/esearch.fcgi",
            params={**common, "term": query, "retmode": "json", "retmax": max_results},
            timeout=s.request_timeout,
        )
        es.raise_for_status()
        ids = es.json().get("esearchresult", {}).get("idlist", [])
        if not ids:
            return pd.DataFrame(columns=UNIFIED_COLUMNS)

        # 2) efetch 获取题录（XML 解析可在此扩展，骨架阶段返回结构化占位）
        ef = requests.get(
            f"{base}/efetch.fcgi",
            params={**common, "id": ",".join(ids), "retmode": "xml"},
            timeout=s.request_timeout,
        )
        ef.raise_for_status()

        # TODO: 使用 xml.etree.ElementTree 解析 <PubmedArticle> 提取
        #   title / AuthorList / Journal / KeywordList / ArticleDate / ELocationID@EIdType=doi
        records = [
            {
                "title": f"PMID:{i}",
                "authors": None,
                "year": None,
                "journal": None,
                "keywords": None,
                "citations": 0,
                "doi": None,
                "abstract": None,
                "affiliations": None,
            }
            for i in ids
        ]
        return self.normalize_columns(pd.DataFrame(records))
