"""ADS 应用指标层。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import ADS_DIR, DWS_DIR


def build_ads(dws_dir: Path | None = None, ads_dir: Path | None = None) -> dict[str, Path]:
    """从 DWS 生成经营日报与类目排行。"""
    dws = dws_dir or DWS_DIR
    out_dir = ads_dir or ADS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    daily = pd.read_parquet(dws / "dws_order_daily.parquet")
    category = pd.read_parquet(dws / "dws_order_category.parquet")

    biz = daily.copy()
    biz["aov"] = (biz["gmv"] / biz["paid_order_cnt"].clip(lower=1)).round(2)
    biz["refund_rate"] = (
        biz["refund_amt"] / biz["gmv"].where(biz["gmv"] > 0, pd.NA)
    ).round(4)
    biz = biz[
        ["dt", "gmv", "order_cnt", "paid_order_cnt", "buyer_cnt", "aov", "refund_amt", "refund_rate"]
    ]

    rank = category.copy()
    rank.insert(0, "rank", range(1, len(rank) + 1))
    rank = rank.rename(columns={"category": "category_name"})

    paths = {
        "ads_biz_daily": out_dir / "ads_biz_daily.parquet",
        "ads_category_rank": out_dir / "ads_category_rank.parquet",
    }
    biz.to_parquet(paths["ads_biz_daily"], index=False)
    rank.to_parquet(paths["ads_category_rank"], index=False)
    return paths
