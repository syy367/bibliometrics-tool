"""配置加载：将 config/settings.yaml 映射为 Settings 对象。"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

# 项目根目录：src/bibliometrics/config.py -> parents[2] = 项目根
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = ROOT / "config" / "settings.yaml"


@dataclass
class Settings:
    project_name: str = "毕设-文献计量学软件"
    version: str = "0.1.0"
    description: str = ""
    raw_data_dir: Path = field(default_factory=lambda: ROOT / "data" / "raw")
    processed_data_dir: Path = field(default_factory=lambda: ROOT / "data" / "processed")
    sample_data_dir: Path = field(default_factory=lambda: ROOT / "data" / "sample")
    db_path: Path = field(
        default_factory=lambda: ROOT / "data" / "processed" / "bibliometrics.db"
    )
    pubmed_email: str = "your_email@example.com"
    pubmed_tool: str = "bibliometrics-tool"
    pubmed_api_key: str = ""
    pubmed_base_url: str = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    crossref_base_url: str = "https://api.crossref.org/works"
    request_timeout: int = 30
    top_n: int = 20
    min_year: int = 2000
    cooccurrence_threshold: int = 2
    page_title: str = "文献计量学分析软件"
    layout: str = "wide"

    def ensure_dirs(self) -> None:
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)
        self.sample_data_dir.mkdir(parents=True, exist_ok=True)


def load_settings(path=DEFAULT_CONFIG_PATH) -> Settings:
    p = Path(path)
    if not p.exists():
        return Settings()
    with p.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    s = Settings()

    proj = cfg.get("project", {})
    s.project_name = proj.get("name", s.project_name)
    s.version = proj.get("version", s.version)
    s.description = proj.get("description", s.description)

    paths = cfg.get("paths", {})
    if paths.get("raw_data"):
        s.raw_data_dir = ROOT / paths["raw_data"]
    if paths.get("processed_data"):
        s.processed_data_dir = ROOT / paths["processed_data"]
    if paths.get("sample_data"):
        s.sample_data_dir = ROOT / paths["sample_data"]
    if paths.get("db"):
        s.db_path = ROOT / paths["db"]

    coll = cfg.get("collection", {})
    pub = coll.get("pubmed", {})
    s.pubmed_email = pub.get("email", s.pubmed_email)
    s.pubmed_tool = pub.get("tool", s.pubmed_tool)
    s.pubmed_api_key = pub.get("api_key", s.pubmed_api_key)
    s.pubmed_base_url = pub.get("base_url", s.pubmed_base_url)
    cr = coll.get("crossref", {})
    s.crossref_base_url = cr.get("base_url", s.crossref_base_url)
    s.request_timeout = coll.get("request_timeout", s.request_timeout)

    ana = cfg.get("analysis", {})
    s.top_n = ana.get("top_n", s.top_n)
    s.min_year = ana.get("min_year", s.min_year)
    s.cooccurrence_threshold = ana.get("cooccurrence_threshold", s.cooccurrence_threshold)

    app = cfg.get("app", {})
    s.page_title = app.get("page_title", s.page_title)
    s.layout = app.get("layout", s.layout)
    return s


_settings: Settings | None = None


def get_settings() -> Settings:
    """返回全局 Settings 单例（首次调用时加载并创建目录）。"""
    global _settings
    if _settings is None:
        _settings = load_settings()
        _settings.ensure_dirs()
    return _settings
