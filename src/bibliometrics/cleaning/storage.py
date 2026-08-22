"""SQLite 存储：建表、写入（按 doi 去重）、读取为 DataFrame。"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import sqlite3

from bibliometrics.config import get_settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS papers (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT,
    authors     TEXT,
    year        INTEGER,
    journal     TEXT,
    keywords    TEXT,
    citations   INTEGER DEFAULT 0,
    doi         TEXT UNIQUE,
    abstract    TEXT,
    affiliations TEXT
);
"""

COLUMNS = [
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


def get_connection(db_path=None) -> sqlite3.Connection:
    s = get_settings()
    path = Path(db_path) if db_path else s.db_path
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute(SCHEMA)
    return conn


def init_db(db_path=None) -> None:
    conn = get_connection(db_path)
    conn.close()


def _to_int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def save_records(df: pd.DataFrame, db_path=None) -> int:
    """将 DataFrame 写入数据库（按 doi 唯一键去重插入）。返回尝试写入条数。"""
    conn = get_connection(db_path)
    sub = df[[c for c in COLUMNS if c in df.columns]].copy()
    n = 0
    for _, row in sub.iterrows():
        conn.execute(
            "INSERT OR IGNORE INTO papers "
            "(title, authors, year, journal, keywords, citations, doi, abstract, affiliations) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                row.get("title"),
                row.get("authors"),
                _to_int(row.get("year")),
                row.get("journal"),
                row.get("keywords"),
                _to_int(row.get("citations")),
                row.get("doi"),
                row.get("abstract"),
                row.get("affiliations"),
            ),
        )
        n += 1
    conn.commit()
    conn.close()
    return n


def load_dataframe(db_path=None) -> pd.DataFrame:
    conn = get_connection(db_path)
    df = pd.read_sql_query("SELECT * FROM papers", conn)
    conn.close()
    return df
