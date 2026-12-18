"""DWS 汇总层。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import DWD_DIR, DWS_DIR


def build_dws(dwd_dir: Path | None = None, dws_dir: Path | None = None) -> dict[str, Path]:
    """从 DWD 明细生成日汇总与类目汇总。"""
    dwd = dwd_dir or DWD_DIR
    out_dir = dws_dir or DWS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    detail = pd.read_parquet(dwd / "dwd_order_detail.parquet")

    daily = (
        detail.groupby("order_date", as_index=False)
        .agg(
            order_cnt=("order_id", "count"),
            paid_order_cnt=("is_paid", "sum"),
            gmv=("gmv", "sum"),
            refund_amt=("refund_amt", "sum"),
            buyer_cnt=("user_id", "nunique"),
        )
        .rename(columns={"order_date": "dt"})
        .sort_values("dt")
        .reset_index(drop=True)
    )
    daily["paid_order_cnt"] = daily["paid_order_cnt"].astype(int)
    daily["gmv"] = daily["gmv"].round(2)
    daily["refund_amt"] = daily["refund_amt"].round(2)

    category = (
        detail.groupby("category", as_index=False)
        .agg(
            order_cnt=("order_id", "count"),
            gmv=("gmv", "sum"),
        )
        .sort_values("gmv", ascending=False)
        .reset_index(drop=True)
    )
    category["gmv"] = category["gmv"].round(2)
    category["aov"] = (category["gmv"] / category["order_cnt"].clip(lower=1)).round(2)

    paths = {
        "dws_order_daily": out_dir / "dws_order_daily.parquet",
        "dws_order_category": out_dir / "dws_order_category.parquet",
    }
    daily.to_parquet(paths["dws_order_daily"], index=False)
    category.to_parquet(paths["dws_order_category"], index=False)
    return paths
