# 特征表与正式模型输入

[下载工作簿](../outputs/reports/stage2/feature_dictionary.xlsx) · [搜索定义](../outputs/reports/stage2/feature_dictionary.html) · [机器字典](../outputs/reports/stage2/feature_dictionary.json)

| 工作表 | 数据行 | 使用方法 |
| --- | ---: | --- |
| 特征拆分 | 445 | 前五列依次为所在表、特征名、特征、计算方法、特征描述。后续列给出筛选、用途、预处理、训练期缺失率及互信息。 |
| 正式模型输入 | 16 | 按[模型输入清单](../data/catalog/stage3_samples_v1.json)的顺序从 1 编号，逐项列明原筛选结果。 |
| 预处理表示 | 9 | 目标编码和八维稀疏投影不重复计作源特征。 |
| 矩阵列映射 | 259 | 逐列追溯第二阶段编码矩阵，按程序下标从 0 开始。 |
| 固定实验对照 | 8 | 区分验证和测试的 AUC、平均精确率。 |

第二阶段在 439 项标量中保留 207 项、排除 232 项，另有 6 项序列输入。第三阶段重新规定了七天模型的 16 列，其中 11 项曾保留，5 项在前一轮曾排除。前一轮中冗余的字段，在不同字段组合中可能仍能提供信息。重算模型时以正式列序为准。

运行 `python scripts/export_feature_dictionary.py --output .cache/feature_dictionary.xlsx` 可在新路径重建工作簿。数值、文字与顺序应一致，导出工具和 Office 版本可能使样式及二进制指纹有所差异。源特征生成基线保留在 `outputs/reports/feature_system_20261029`，供历史指纹核对。
