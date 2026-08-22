"""初始化 SQLite 数据库。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from bibliometrics.cleaning.storage import init_db  # noqa: E402
from bibliometrics.config import get_settings  # noqa: E402


def main():
    s = get_settings()
    init_db()
    print(f"数据库已初始化：{s.db_path}")


if __name__ == "__main__":
    main()
