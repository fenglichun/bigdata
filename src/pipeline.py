"""一键 ETL 管线入口。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from src.config import ADS_DIR, DWD_DIR, DWS_DIR, ODS_DIR, RAW_DIR, WAREHOUSE_DIR
from src.etl.ads import build_ads
from src.etl.dwd import build_dwd
from src.etl.dws import build_dws
from src.etl.ingest import ingest
from src.generate_sample_data import generate


def run(generate_raw: bool = True, seed: int = 42) -> dict:
    """执行 raw → ODS → DWD → DWS → ADS。"""
    if generate_raw or not (RAW_DIR / "orders.csv").exists():
        generate(raw_dir=RAW_DIR, seed=seed)

    ods_out = ingest()
    dwd_out = build_dwd()
    dws_out = build_dws()
    ads_out = build_ads()

    summary = {
        "raw_dir": str(RAW_DIR),
        "warehouse_dir": str(WAREHOUSE_DIR),
        "ods": {k: str(v) for k, v in ods_out.items()},
        "dwd": str(dwd_out),
        "dws": {k: str(v) for k, v in dws_out.items()},
        "ads": {k: str(v) for k, v in ads_out.items()},
        "layers": {
            "ods": str(ODS_DIR),
            "dwd": str(DWD_DIR),
            "dws": str(DWS_DIR),
            "ads": str(ADS_DIR),
        },
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="电商订单数仓 MVP 管线")
    parser.add_argument(
        "--no-generate",
        action="store_true",
        help="不重新生成样例数据（若 raw 已存在则直接使用）",
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    summary = run(generate_raw=not args.no_generate, seed=args.seed)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("\n管线执行完成。")


if __name__ == "__main__":
    main()
