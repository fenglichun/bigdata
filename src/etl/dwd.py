"""DWD 明细层：清洗 + 维度关联。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import DWD_DIR, ODS_DIR, ORDER_STATUS_MAP, PAID_STATUSES, REFUND_STATUSES


def _normalize_status(value: object) -> str | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    key = str(value).strip().lower()
    return ORDER_STATUS_MAP.get(key)


def build_dwd(ods_dir: Path | None = None, dwd_dir: Path | None = None) -> Path:
    """从 ODS 构建订单明细宽表。"""
    ods = ods_dir or ODS_DIR
    dwd = dwd_dir or DWD_DIR
    dwd.mkdir(parents=True, exist_ok=True)

    users = pd.read_parquet(ods / "ods_users.parquet")
    products = pd.read_parquet(ods / "ods_products.parquet")
    orders = pd.read_parquet(ods / "ods_orders.parquet")

    orders = orders.copy()
    orders["user_id"] = orders["user_id"].astype("string").str.strip()
    orders["product_id"] = orders["product_id"].astype("string").str.strip()
    orders["order_id"] = orders["order_id"].astype("string").str.strip()
    orders["amount"] = pd.to_numeric(orders["amount"], errors="coerce")
    orders["status_std"] = orders["status"].map(_normalize_status)
    orders["order_time"] = pd.to_datetime(orders["order_time"], errors="coerce")

    valid = (
        orders["order_id"].notna()
        & (orders["order_id"] != "")
        & orders["user_id"].notna()
        & (orders["user_id"] != "")
        & orders["product_id"].notna()
        & (orders["product_id"] != "")
        & orders["amount"].notna()
        & (orders["amount"] > 0)
        & orders["status_std"].notna()
        & orders["order_time"].notna()
    )
    orders = orders.loc[valid].copy()

    detail = orders.merge(users, on="user_id", how="left").merge(
        products, on="product_id", how="left"
    )
    detail["is_paid"] = detail["status_std"].isin(PAID_STATUSES)
    detail["is_refunded"] = detail["status_std"].isin(REFUND_STATUSES)
    detail["order_date"] = detail["order_time"].dt.strftime("%Y-%m-%d")
    detail["gmv"] = detail["amount"].where(detail["is_paid"], 0.0)
    detail["refund_amt"] = detail["amount"].where(detail["is_refunded"], 0.0)

    keep_cols = [
        "order_id",
        "user_id",
        "user_name",
        "city",
        "product_id",
        "product_name",
        "category",
        "price",
        "amount",
        "status",
        "status_std",
        "order_time",
        "order_date",
        "is_paid",
        "is_refunded",
        "gmv",
        "refund_amt",
    ]
    detail = detail[keep_cols].sort_values(["order_date", "order_id"]).reset_index(drop=True)

    out = dwd / "dwd_order_detail.parquet"
    detail.to_parquet(out, index=False)
    return out
