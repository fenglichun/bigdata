# ADS / DWS 查询说明

本 MVP 结果落在 Parquet。可用 Pandas / DuckDB / Spark SQL 查询。以下为口径说明与等价 SQL。

## 1. 经营日报（ads_biz_daily）

字段：

| 字段 | 含义 |
|------|------|
| dt | 订单日期 |
| gmv | 已支付相关订单金额合计（含退款订单原金额） |
| order_cnt | 有效订单数 |
| paid_order_cnt | 支付相关订单数 |
| buyer_cnt | 独立买家数 |
| aov | 客单价 = gmv / paid_order_cnt |
| refund_amt | 退款金额 |
| refund_rate | 退款率 = refund_amt / gmv |

等价 SQL：

```sql
SELECT
  dt,
  gmv,
  order_cnt,
  paid_order_cnt,
  buyer_cnt,
  ROUND(gmv / NULLIF(paid_order_cnt, 0), 2) AS aov,
  refund_amt,
  ROUND(refund_amt / NULLIF(gmv, 0), 4) AS refund_rate
FROM dws_order_daily
ORDER BY dt;
```

Python 快速查看：

```python
import pandas as pd
print(pd.read_parquet("data/warehouse/ads/ads_biz_daily.parquet"))
```

## 2. 类目排行（ads_category_rank）

```sql
SELECT
  ROW_NUMBER() OVER (ORDER BY gmv DESC) AS rank,
  category AS category_name,
  order_cnt,
  gmv,
  ROUND(gmv / NULLIF(order_cnt, 0), 2) AS aov
FROM dws_order_category
ORDER BY gmv DESC;
```

## 3. 从 DWD 重算某日 GMV（校验用）

```sql
SELECT
  order_date AS dt,
  ROUND(SUM(CASE WHEN is_paid THEN amount ELSE 0 END), 2) AS gmv
FROM dwd_order_detail
GROUP BY order_date
ORDER BY dt;
```
