# 架构设计

## 1. 总览

```text
data/raw (CSV)
    │
    ▼
┌─────────┐   ingest    ┌─────┐
│ 业务导出 │ ──────────► │ ODS │  原始贴源层
└─────────┘             └──┬──┘
                           │ clean + dim join
                           ▼
                        ┌─────┐
                        │ DWD │  明细事实/维度层
                        └──┬──┘
                           │ aggregate
                           ▼
                        ┌─────┐
                        │ DWS │  轻度汇总层
                        └──┬──┘
                           │ metrics
                           ▼
                        ┌─────┐
                        │ ADS │  应用指标层
                        └─────┘
```

MVP 使用 **Pandas + Parquet** 在本地模拟数仓分层。分层命名与职责对齐常见离线数仓实践，后续可无损迁移到 Spark/Hive/Iceberg。

## 2. 目录结构

```text
bigdata/
├── data/
│   ├── raw/                 # 原始样例 CSV
│   └── warehouse/
│       ├── ods/
│       ├── dwd/
│       ├── dws/
│       └── ads/
├── docs/
│   ├── requirements.md
│   └── architecture.md
├── sql/
│   └── ads_queries.md       # 指标查询说明
├── src/
│   ├── __init__.py
│   ├── config.py            # 路径与常量
│   ├── pipeline.py          # 一键编排入口
│   ├── generate_sample_data.py
│   └── etl/
│       ├── ingest.py
│       ├── dwd.py
│       ├── dws.py
│       └── ads.py
├── tests/
├── requirements.txt
└── README.md
```

## 3. 分层职责与表设计

### 3.1 ODS（Operational Data Store）

| 表 | 来源 | 说明 |
|----|------|------|
| `ods_users` | users.csv | 用户贴源 |
| `ods_products` | products.csv | 商品贴源 |
| `ods_orders` | orders.csv | 订单贴源 |

原则：保留原始字段语义；只做列名规范化与基础类型推断。

### 3.2 DWD（Data Warehouse Detail）

| 表 | 说明 |
|----|------|
| `dwd_order_detail` | 订单明细事实宽表：订单 + 用户 + 商品 |

关键规则：

- 丢弃 `user_id` / `product_id` / `order_id` 为空的行
- 丢弃 `amount <= 0` 的行
- 状态映射到标准枚举
- 派生字段：`is_paid`、`is_refunded`、`order_date`

### 3.3 DWS（Data Warehouse Summary）

| 表 | 粒度 | 主要指标 |
|----|------|----------|
| `dws_order_daily` | 日 | order_cnt, paid_order_cnt, gmv, refund_amt, buyer_cnt |
| `dws_order_category` | 类目 | order_cnt, gmv, aov |

### 3.4 ADS（Application Data Service）

| 表 | 用途 |
|----|------|
| `ads_biz_daily` | 经营日报（含客单价、退款率） |
| `ads_category_rank` | 类目 GMV 排行 |

## 4. 管线编排

入口：`python -m src.pipeline`

执行顺序：

1. （可选）生成样例 raw 数据
2. ingest → ODS
3. dwd 变换
4. dws 汇总
5. ads 指标

每一步读写本地 Parquet，便于排查中间结果。

## 5. 技术选型说明

| 选型 | 理由 |
|------|------|
| Python 3.10+ | 环境友好，学习成本低 |
| Pandas | 千～万级样例足够；API 接近 Spark DataFrame |
| Parquet | 列存、跨引擎通用，方便后续接 Spark |
| Pytest | 锁定清洗与聚合口径 |

**刻意不做（MVP）**：HDFS、Hive Metastore、Yarn、Flink。文档与分层命名已为后续替换预留边界。

## 6. 数据流与幂等

- 每次运行覆盖对应层输出目录中的目标表文件
- 以 raw CSV 为唯一真相源；warehouse 可整体删除后重建
- 样例数据生成使用固定随机种子，保证可重复演示

## 7. 扩展路径

1. 将 `etl/*.py` 中的 Pandas 实现替换为 Spark DataFrame，路径契约保持不变
2. 为 ODS/DWD 增加 `dt` 分区，支持按日增量
3. 用调度器按依赖触发 `ingest → dwd → dws → ads`
4. ADS 同步到 OLAP / BI
