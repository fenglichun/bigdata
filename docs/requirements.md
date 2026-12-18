# 需求说明（MVP）

## 1. 背景与目标

本仓库提供一套**可本地运行**的电商订单主题大数据入门工程，演示从原始数据采集到数仓分层加工，再到业务指标输出的完整链路。

目标读者：希望快速理解 ODS → DWD → DWS → ADS 分层思想，并能在本机一键跑通的学习者/工程师。

## 2. 业务范围（MVP）

主题域：**电商订单（Order）**

| 能力 | MVP 是否包含 | 说明 |
|------|-------------|------|
| 原始订单/用户/商品数据采集 | ✅ | CSV 样例数据模拟业务库导出 |
| 数据清洗与标准化 | ✅ | 去空、类型转换、状态码映射 |
| 数仓分层（ODS/DWD/DWS/ADS） | ✅ | 每层产出 Parquet |
| 核心经营指标 | ✅ | GMV、订单量、客单价、退款率等 |
| 实时流处理（Flink 等） | ❌ | 后续迭代 |
| 调度系统（Airflow 等） | ❌ | 后续迭代 |
| 前端可视化大屏 | ❌ | 可用 SQL/`ads` 结果自行对接 BI |

## 3. 用户故事

1. 作为数据分析师，我希望有一份清晰的分层表说明，以便理解每层数据含义。
2. 作为开发者，我希望执行一条命令即可完成全链路 ETL，并在 `data/warehouse/` 看到结果。
3. 作为学习者，我希望用 SQL 示例直接查询 ADS 层指标，验证业务结论。

## 4. 功能需求

### 4.1 数据采集（Ingest）

- 输入：`data/raw/` 下的 CSV（`users.csv`、`products.csv`、`orders.csv`）
- 输出：ODS 层 Parquet，字段尽量保持原始语义，仅做最小必要规范化（列名、编码）

### 4.2 清洗与明细（DWD）

- 过滤无效订单（金额 ≤ 0、缺失关键 ID）
- 统一订单状态：`created` / `paid` / `shipped` / `completed` / `refunded` / `cancelled`
- 关联用户与商品维度，形成订单明细宽表

### 4.3 汇总（DWS）

- 按日汇总：订单量、支付订单量、GMV、退款金额、独立买家数
- 按类目汇总：类目 GMV、订单量、客单价

### 4.4 应用指标（ADS）

- 经营日报：日期、GMV、订单量、客单价、退款率、支付转化相关指标
- 类目排行：按 GMV Top N

### 4.5 查询与验证

- 提供 `sql/` 下可直接对照 ADS/DWS 结果的查询说明
- 提供单元测试，校验关键聚合逻辑与清洗规则

## 5. 非功能需求

| 项 | 要求 |
|----|------|
| 可运行性 | 仅需 Python 3.10+ 与 `requirements.txt` 依赖，无需 Hadoop/YARN 集群 |
| 可重复性 | 同一份 raw 数据多次运行结果一致 |
| 可扩展性 | 分层目录与模块边界清晰，便于后续替换为 Spark/Hive |
| 性能 | MVP 数据量级为千级～万级样例，秒级完成 |

## 6. 验收标准

1. `python -m src.pipeline` 成功退出码为 0
2. 生成 `data/warehouse/{ods,dwd,dws,ads}/` 下对应 Parquet
3. ADS 经营日报至少包含：`dt`、`gmv`、`order_cnt`、`aov`、`refund_rate`
4. `pytest` 全部通过
5. README 可独立指导新同学跑通

## 7. 后续迭代建议

- 引入 PySpark local / Spark on K8s
- 增加分区字段与增量加载
- 对接 Airflow / DolphinScheduler
- 增加实时 CDC（订单状态变更）
- 输出到 PostgreSQL / ClickHouse 供 BI 使用
