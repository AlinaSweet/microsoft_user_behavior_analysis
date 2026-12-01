# 前三阶段复核

复核日期为 2026-12-01。第三阶段 3.1 至 3.5 逐项对应原始任务。数据工程在交付数据规模下验收，第二阶段增加冻结特征跨截点稳定性。各版本的历史测量保留生成时点。 [原始大纲](../../../docs/requirements/project_brief.pdf) · [任务台账](../../../docs/project_roadmap.md)

| 任务 | 本轮复核结论 | 证据 |
|---|---|---|
| 1.1 工程环境与版本管理 | 锁定 Python 3.12 环境、质量门禁、版本管理与干净克隆验证入口可用 | [工程化说明](../../../docs/stage1_completion.md) · [跨平台复现](../../../docs/reproduction.md) |
| 1.2 文献与技术栈 | 5 篇论文及业务、技术与实验比较齐全，文献与项目实测分别登记 | [文献目录](../../../docs/research/) · [文献审计](../stage1_step2_audit.json) |
| 1.3 加载、清洗、质量 | 12,256,906 条源记录全量处理。不同四元组 6,213,379 个。小时级重复及异常按已确认规则保留和单列 | [清洗审计](../stage1_step3/quality.json) · [重复政策](../../../docs/duplicate_policy.md) |
| 1.4 Parquet 与中间表 | 压缩、格式转换、用户/商品/时间聚合均有产物，原始次数进入全记录基表 | [预处理测量](../stage1_step4/README.md) · [现有基表](../../../data/catalog/base_raw_v2.json) |
| 2.1 SQLite 和 SQL | 全记录入库、完整性与外键通过。11 项 SQL 具备脚本和报告 | [SQLite 证据](../stage2_step1_20261024/README.md) |
| 2.2 特征体系 | 439 个标量、6 类逻辑序列、4,426,649 行跨四截点宽表，键和值有独立验收 | [字典](../stage2/feature_dictionary.html) · [宽表审计](../prejoined_wide_20261107/audit.json) |
| 2.3 预处理与有效性 | 259 列冻结矩阵。补做先前缺少的 207 字段、三截点、六个用户切片，共 3,726 条统计 | [冻结矩阵](../../../data/catalog/stage2_complete_v1.json) · [稳定性专项](../stage2_stability_v1/README.md) |
| 2.4 探索分析 | 原有 EDA、17 个在线视图、指标卡与分母完整。无节假日观测 | [EDA 审计](../stage2/eda_audit.json) · [看板一](https://alinasweet.github.io/microsoft_user_behavior_analysis/) |
| 3.1 样本和划分 | 3,209,732 条成熟样本、10,435 正例，1,216,917 条未成熟样本空标签，时间回测和分组分层均有证据 | [划分与不平衡对照](../stage3_sampling_v1/README.md) |
| 3.2 传统模型 | 基线及调优共 36 次试验，LightGBM 的冻结测试 AUC 为 0.840854 | [传统模型验收](../stage3_traditional_v1/README.md) |
| 3.3 深度模型 | GRU/LSTM、DIN 与多头注意力六组对照。验证选出的 GRU 测试 AUC 为 0.780524 | [深度模型验收](../stage3_deep_v1/README.md) |
| 3.4 融合与解释 | 用户隔离的二层拟合和选型，Stacking 测试 AUC 为 0.840932，SHAP 加和与分群通过 | [融合和解释验收](../stage3_ensemble_v1/README.md) |
| 3.5 业务落地模拟 | 全量测试历史回放、用户分流演练、正式实验指标/周期、增量收益敏感性和模型看板已交付 | [模拟与收益](../stage3_business_v1/README.md) · [看板二](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/) |

## 实际复核记录

使用已登记 CSV 重放清洗与预处理，源 SHA-256、行数和 Parquet 读回值均通过。独立核对 SQLite 与 682,940 个用户小时上的十项聚合、四个预测截点的候选统计及 11 个保存 SQL 结果，全量差异为 0。模型看板的七个全窗指标及混淆计数与冻结报告一致。 [本次审计](audit.json)

## 时间边界和业务边界

三个模型截点为 2025-11-25、12-02 和 12-09。只使用截点前的历史，随后七天的标签首尾相接。12-19 整批标签保持缺失。阈值和模型选择冻结后才评估测试，3.5 的逐日标签与 3.1 七日标签按三键对齐。2.3 新诊断沿用训练边界，不修改既有模型或标签。共现覆盖下降且罕见人群正例不足的项目单列。现有源量级仍为约 1,226 万条，一亿条压力实测未执行。节假日、金额、渠道曝光和真实触达增量维持各自的数据边界。

GitHub 使用代码、配置、可追溯报告及聚合视图。两个同字节的历史支持副本已清理，清单保留规范文件及恢复位置。 [本轮清理清单](../../../docs/repository_cleanup_20261201.json) · [历史验收](../stage1_stage2_review_20261114_01/completion_report.md)
