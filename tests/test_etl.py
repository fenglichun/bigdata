"""ETL 清洗与汇总口径测试。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.etl.ads import build_ads
from src.etl.dwd import build_dwd
from src.etl.dws import build_dws
from src.etl.ingest import ingest
from src.generate_sample_data import generate


@pytest.fixture()
def warehouse(tmp_path: Path) -> dict[str, Path]:
    raw = tmp_path / "raw"
    ods = tmp_path / "ods"
    dwd = tmp_path / "dwd"
    dws = tmp_path / "dws"
    ads = tmp_path / "ads"
    generate(raw_dir=raw, seed=42)
    ingest(raw_dir=raw, ods_dir=ods)
    build_dwd(ods_dir=ods, dwd_dir=dwd)
    build_dws(dwd_dir=dwd, dws_dir=dws)
    build_ads(dws_dir=dws, ads_dir=ads)
    return {"raw": raw, "ods": ods, "dwd": dwd, "dws": dws, "ads": ads}


def test_ingest_creates_ods_tables(warehouse: dict[str, Path]) -> None:
    ods = warehouse["ods"]
    assert (ods / "ods_users.parquet").exists()
    assert (ods / "ods_products.parquet").exists()
    assert (ods / "ods_orders.parquet").exists()


def test_dwd_filters_invalid_rows(warehouse: dict[str, Path]) -> None:
    raw_orders = pd.read_csv(warehouse["raw"] / "orders.csv")
    detail = pd.read_parquet(warehouse["dwd"] / "dwd_order_detail.parquet")
    assert len(detail) < len(raw_orders)
    assert (detail["amount"] > 0).all()
    assert detail["user_id"].ne("").all()
    assert detail["product_id"].ne("").all()
    assert detail["status_std"].isin(
        {"created", "paid", "shipped", "completed", "refunded", "cancelled"}
    ).all()


def test_ads_biz_daily_columns_and_aov(warehouse: dict[str, Path]) -> None:
    biz = pd.read_parquet(warehouse["ads"] / "ads_biz_daily.parquet")
    required = {"dt", "gmv", "order_cnt", "aov", "refund_rate"}
    assert required.issubset(biz.columns)
    assert len(biz) > 0
    recomputed = (biz["gmv"] / biz["paid_order_cnt"].clip(lower=1)).round(2)
    pd.testing.assert_series_equal(biz["aov"], recomputed, check_names=False)


def test_category_rank_ordered_by_gmv(warehouse: dict[str, Path]) -> None:
    rank = pd.read_parquet(warehouse["ads"] / "ads_category_rank.parquet")
    assert list(rank["rank"]) == list(range(1, len(rank) + 1))
    assert rank["gmv"].is_monotonic_decreasing
