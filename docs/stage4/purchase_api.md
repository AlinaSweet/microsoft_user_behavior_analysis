# 购买预测 Python API

本接口交付第三阶段 3.1 选定的自然分布逻辑回归、验证期概率校准及分类阈值。调用方提供逐小时行为 CSV，即可构造样本、训练、保存模型并为尚无标签的用户–商品对评分。3.2–3.4 的七个研究模型仍通过各自训练脚本和模型清单复现。[策略冻结记录](../../outputs/reports/stage3_ranking_review_v1/validation_selection.json) · [研究流水线](../reproduction.md)

## 安装与示例

使用 64 位 Python 3.12，在仓库根目录激活虚拟环境。轻量环境使用 [API 锁定清单](../../requirements-api.txt)，适合复用 CSV 接入、七日样本、训练和预测。全量研究流程的安装方式见[复现说明](../reproduction.md)。

```text
python -m pip install --no-deps -r requirements-api.txt
python -m pip install --no-deps --no-build-isolation .
python examples/purchase_workflow.py
```

最后一行使用自动生成的四周合成数据，演示导入、训练、保存、重新加载和预测。它仅验证使用方式。若需分发 wheel，在根目录运行 `python -m pip wheel --no-deps --no-build-isolation --wheel-dir dist .`，接收方在相同的锁定环境中安装该 wheel 即可。核验命令 `python scripts/verify_purchase_package.py` 会在临时目录安装并测试真实发行包。[完整示例](../../examples/purchase_workflow.py)

## 接入真实事件

必需字段为 `time,user_id,item_id,item_category,behavior_type`。时间为源业务日历的 `YYYY-MM-DD HH`，其余列按字符串读取，商品与用户 ID 的前导零会保留。行为码 1、2、3、4 分别为浏览、收藏、加购、购买。给定期间内同一用户、商品、行为和小时的重复行按出现次数保留。相同商品在一个历史窗口须有唯一类目。传入的起止日期由数据提供方确认，空白时段是否断流不能从交易记录本身推断。[时间、地区及代理指标口径](../business_conventions.md)

```python
from datetime import date
from pathlib import Path
import joblib

from user_behavior_analysis.api.purchase import (
    build_features, build_samples, open_events, predict, train,
)

with open_events(Path("data/raw/user_behavior.csv"),
                 date(2025, 11, 18), date(2025, 12, 19)) as log:
    training = build_samples(log, date(2025, 11, 25))
    validation = build_samples(log, date(2025, 12, 2))
    model = train(training, validation)
    joblib.dump(model, "purchase.joblib")
    # 12 月 19 日只准备过去七天的候选和输入。
    future = build_features(log, date(2025, 12, 19))
    scores = predict(joblib.load("purchase.joblib"), future)

top = scores.sort_values(
    ["user_id", "probability", "item_id"], ascending=[True, False, True]
).drop_duplicates("user_id")
```

示例中的每用户 Top-1 是固定预算排序。返回的 `selected` 则是冻结 F1 阈值下的分类结果，两者的触达量可以不同。仅加载由自己或受信方生成、与当前依赖版本相容的 joblib 文件。

| 接口 | 参数、输出和边界 |
|---|---|
| `open_events(source, start, end)` | `Path, date, date`，覆盖区间为 `[start,end)`，至少七个完整日。只读 CSV，临时按小时聚合到 Parquet。返回上下文内有效的 `EventHistory`，退出时清理。 |
| `build_features(log, cutoff)` | 返回 pandas DataFrame，每个历史用户–商品对一行。列为 `as_of_time,user_id,item_id,pair_source_max_event_time` 和常量 `FEATURES` 的 16 列历史比例。候选必须在 `[cutoff−7天,cutoff)` 出现，特征中缺失比例保留至训练期填补。 |
| `build_samples(log, cutoff)` | 在同一候选集上添加 `label_start,label_end_exclusive,target`。当 `[cutoff,cutoff+7天)` 内同一对有购买时为 1，否则为 0。缺少观察期时抛出异常。 |
| `train(train_rows, validation_rows)` | 返回 `PurchaseModel`。两个时间窗各含两类，训练标签需在验证截点前或恰好成熟。验证校准用户与决策用户按稳定哈希隔离。决策组需有两类；可用的正斜率 Sigmoid 只有在决策组 Brier 更低时才使用。阈值从决策组冻结。 |
| `predict(model, rows)` | 单一截点需达到 `model.available_from`。输出三键以及 `raw_probability,probability,selected`，保持输入行序。前者是逻辑回归原始分数，中者是选定的概率口径，末列是分数大于等于阈值的布尔结果。 |

输入契约错误、历史窗不足、未成熟标签、重复主键和未来事件时间触发 `ValueError`。文件不存在触发 `FileNotFoundError`，格式损坏也可能由底层 CSV 解析器直接报错。空候选在预测时返回相同结构的空表。源时间为小时且时区未登记，接口使用无时区的源日历日期。[特征 SQL](../../src/user_behavior_analysis/assets/purchase/prior_features.sql) · [接口测试](../../tests/integration/test_purchase_api.py)

## 用原始数据核验

先通过全量重建生成 3.1 的自然分割、模型及排序复核，`full` 会自动对本接口做末端重放。已有原项目登记产物时，也可将 `PYTHONPATH` 指向 `src`，执行以下命令，输出路径需为新文件。

```text
python scripts/audit_purchase_api.py --csv data/raw/user_behavior.csv --output outputs/reproduction/api_replay_check.json
```

登记源上，三个成熟窗口的候选键、最近事件、标签及 16 个 float32 特征逐行匹配，测试集原始概率、校准概率最大绝对差均为 0，阈值判断差异为 0。最终无标签截点评分 1,216,917 对。该核验面向批量历史回放，不提供在线延迟承诺。[机器核验记录](../../outputs/reports/stage4_v1/api_replay.json)
