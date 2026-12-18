# bigdata

电商订单主题的**本地可运行**大数据入门工程：演示 ODS → DWD → DWS → ADS 离线数仓分层与核心经营指标产出。

## 快速开始

```bash
python3 -m pip install -r requirements.txt
python3 -m src.pipeline
python3 -m pytest -q
```

管线会：

1. 生成（或复用）`data/raw/` 样例 CSV  
2. 写出 `data/warehouse/{ods,dwd,dws,ads}/` 各层 Parquet  
3. 打印各层输出路径摘要  

仅使用已有 raw、不重新生成样例：

```bash
python3 -m src.pipeline --no-generate
```

查看 ADS 经营日报：

```bash
python3 -c "import pandas as pd; print(pd.read_parquet('data/warehouse/ads/ads_biz_daily.parquet'))"
```

## 文档

| 文档 | 说明 |
|------|------|
| [docs/requirements.md](docs/requirements.md) | 需求、验收标准、后续迭代 |
| [docs/architecture.md](docs/architecture.md) | 分层架构、表设计、扩展路径 |
| [sql/ads_queries.md](sql/ads_queries.md) | ADS/DWS 指标口径与等价 SQL |

## 分层一览

```text
raw CSV → ODS(贴源) → DWD(明细清洗) → DWS(汇总) → ADS(应用指标)
```

- **ODS**：用户 / 商品 / 订单贴源表  
- **DWD**：`dwd_order_detail` 订单明细宽表  
- **DWS**：日汇总、类目汇总  
- **ADS**：经营日报、类目 GMV 排行  

## 技术说明

MVP 使用 **Python + Pandas + Parquet**，无需 Hadoop/Spark 集群，便于本机演示。分层命名与目录契约对齐常见离线数仓，便于后续替换为 Spark/Hive。

## 仓库信息

- GitHub：https://github.com/fenglichun/bigdata  
- 本地路径：`/workspace`（Cloud Agent）或克隆后的仓库根目录  
