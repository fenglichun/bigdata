"""生成可重复的电商样例原始数据。"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from src.config import RAW_DIR


CATEGORIES = ["数码", "服饰", "家居", "美妆", "食品"]
CITIES = ["北京", "上海", "广州", "深圳", "杭州", "成都"]


def generate(raw_dir: Path | None = None, seed: int = 42) -> dict[str, Path]:
    """写入 users/products/orders 三份 CSV，返回路径映射。"""
    out = raw_dir or RAW_DIR
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    users = pd.DataFrame(
        {
            "user_id": [f"U{i:04d}" for i in range(1, 51)],
            "user_name": [f"user_{i}" for i in range(1, 51)],
            "city": rng.choice(CITIES, size=50),
            "register_date": pd.date_range("2024-01-01", periods=50, freq="2D").strftime(
                "%Y-%m-%d"
            ),
        }
    )

    products = pd.DataFrame(
        {
            "product_id": [f"P{i:03d}" for i in range(1, 31)],
            "product_name": [f"商品_{i}" for i in range(1, 31)],
            "category": rng.choice(CATEGORIES, size=30),
            "price": np.round(rng.uniform(19.9, 999.0, size=30), 2),
        }
    )

    n_orders = 200
    status_codes = rng.choice(
        ["0", "1", "2", "3", "4", "5"],
        size=n_orders,
        p=[0.08, 0.25, 0.2, 0.3, 0.1, 0.07],
    )
    amounts = np.round(rng.uniform(20.0, 1500.0, size=n_orders), 2)
    # 故意混入少量脏数据，便于演示清洗
    amounts[0] = 0
    amounts[1] = -10

    order_days = pd.date_range("2024-06-01", "2024-06-14", freq="D")
    picked_days = rng.choice(order_days.to_numpy(), size=n_orders)
    hours = rng.integers(0, 24, size=n_orders)
    minutes = rng.integers(0, 60, size=n_orders)
    order_times = [
        f"{pd.Timestamp(day).strftime('%Y-%m-%d')} {hour:02d}:{minute:02d}:00"
        for day, hour, minute in zip(picked_days, hours, minutes)
    ]
    orders = pd.DataFrame(
        {
            "order_id": [f"O{i:05d}" for i in range(1, n_orders + 1)],
            "user_id": rng.choice(users["user_id"], size=n_orders),
            "product_id": rng.choice(products["product_id"], size=n_orders),
            "amount": amounts,
            "status": status_codes,
            "order_time": order_times,
        }
    )
    # 缺失关键 ID
    orders.loc[2, "user_id"] = None
    orders.loc[3, "product_id"] = ""

    paths = {
        "users": out / "users.csv",
        "products": out / "products.csv",
        "orders": out / "orders.csv",
    }
    users.to_csv(paths["users"], index=False)
    products.to_csv(paths["products"], index=False)
    orders.to_csv(paths["orders"], index=False)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="生成电商样例原始 CSV")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=None, help="输出目录，默认 data/raw")
    args = parser.parse_args()
    paths = generate(raw_dir=args.out, seed=args.seed)
    for name, path in paths.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
