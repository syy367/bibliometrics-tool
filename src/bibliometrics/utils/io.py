"""文件读写辅助。"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from bibliometrics.config import get_settings


def read_records(path) -> pd.DataFrame:
    """读取文献数据文件（目前支持 CSV），返回 DataFrame。"""
    p = Path(path)
    if p.suffix.lower() == ".csv":
        return pd.read_csv(p)
    raise ValueError(f"暂不支持的文件类型: {p.suffix}")


def load_sample() -> pd.DataFrame:
    """加载示例数据集。"""
    s = get_settings()
    sample_file = s.sample_data_dir / "sample_records.csv"
    if not sample_file.exists():
        raise FileNotFoundError(f"示例数据缺失: {sample_file}")
    return pd.read_csv(sample_file)
