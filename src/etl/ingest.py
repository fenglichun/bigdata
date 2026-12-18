"""ODS 贴源层：CSV → Parquet。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import ODS_DIR, RAW_DIR


def _read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"缺少原始文件: {path}")
    return pd.read_csv(path)


def ingest(raw_dir: Path | None = None, ods_dir: Path | None = None) -> dict[str, Path]:
    """读取 raw CSV，写出 ODS Parquet。"""
    raw = raw_dir or RAW_DIR
    ods = ods_dir or ODS_DIR
    ods.mkdir(parents=True, exist_ok=True)

    tables = {
        "ods_users": _read_csv(raw / "users.csv"),
        "ods_products": _read_csv(raw / "products.csv"),
        "ods_orders": _read_csv(raw / "orders.csv"),
    }

    outputs: dict[str, Path] = {}
    for name, df in tables.items():
        # 列名规范化：去空白、小写
        df = df.copy()
        df.columns = [c.strip().lower() for c in df.columns]
        out = ods / f"{name}.parquet"
        df.to_parquet(out, index=False)
        outputs[name] = out
    return outputs
