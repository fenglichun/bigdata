"""项目路径与业务常量。"""

from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
WAREHOUSE_DIR = DATA_DIR / "warehouse"

ODS_DIR = WAREHOUSE_DIR / "ods"
DWD_DIR = WAREHOUSE_DIR / "dwd"
DWS_DIR = WAREHOUSE_DIR / "dws"
ADS_DIR = WAREHOUSE_DIR / "ads"

# 原始状态码 → 标准状态
ORDER_STATUS_MAP = {
    "0": "created",
    "1": "paid",
    "2": "shipped",
    "3": "completed",
    "4": "refunded",
    "5": "cancelled",
    "created": "created",
    "paid": "paid",
    "shipped": "shipped",
    "completed": "completed",
    "refunded": "refunded",
    "cancelled": "cancelled",
}

PAID_STATUSES = {"paid", "shipped", "completed", "refunded"}
REFUND_STATUSES = {"refunded"}
