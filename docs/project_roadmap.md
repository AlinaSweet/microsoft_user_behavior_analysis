# 项目任务与验收台账

依据用户提供的[原始大纲](requirements/project_brief.pdf)，共 17 项。四阶段在 v1.0.0 首次交付，1.0.1 更新看板、特征表、总报告与简报。
已确认的数据缺失使用代理口径，逐项边界见[第二阶段验收表](../outputs/reports/stage2/requirements_matrix.md)。

| 编号 | 任务 | 当前状态 | 当前证据 |
|---|---|---|---|
| s1_01 | 工程化环境与版本管理 | 完成，持续回归 | [工程说明](stage1_completion.md)、[阶段验收](../outputs/reports/stage1/audit.json) |
| s1_02 | 文献与技术栈储备 | 完成 | [研究目录](research/README.md)、阶段验收内研究检查 |
| s1_03 | 全量加载、清洗与质量分析 | 完成，含 1.10 亿行重复输入压力测试 | [清洗规则](cleaning_rules.md)、[重复值政策](duplicate_policy.md)、[实测结果](../outputs/reports/stage1/stress_cleaning.json) |
| s1_04 | 压缩、Parquet与基础中间表 | 完成 | [预处理规则](preprocessing_rules.md)、[原始测量](../outputs/reports/stage1_step4/README.md) |
| s2_01 | SQLite与SQL基础分析 | 完成 | [方法](sqlite_analysis.md)、[11项结果](../outputs/reports/stage2_step1_20261024/README.md) |
| s2_02 | 全维度特征体系 | 完成 | [特征体系](feature_system.md)、[445 项定义与 16 个输入](../outputs/reports/stage2/feature_dictionary.xlsx)、四截点预拼接层 |
| s2_03 | 特征预处理与有效性验证 | 已完成，含冻结特征跨截点和分用户群稳定性 | [分组筛选](feature_validation.md)、[编码与稀疏预嵌入](stage2_preprocessing.md)、[全量重放](../outputs/reports/stage2/audit.json)、[稳定性专项](../outputs/reports/stage2_stability_v1/README.md) |
| s2_04 | 多维度探索性分析 | 核心完成；在线入口与展示细项已补齐 | [联动看板](eda_dashboard1.md)、[图表和洞察](../outputs/reports/stage2/README.md) |
| s3_01 | 样本与数据划分 | 已完成并复核。7 天对级样本、时间回测、7:2:1 分组分层、不平衡策略与概率校准已实测 | [方法](stage3_sampling.md) · [3.1 复核](../outputs/reports/stage3_traditional_v1/stage31_review.json) · [滚动排序与校准](../outputs/reports/stage3_ranking_review_v1/README.md) · [数据清单](../data/catalog/stage3_samples_v1.json) |
| s3_02 | 传统模型与调优 | 已完成。逻辑回归、XGBoost、LightGBM 基线与 36 次 Optuna 试验。按时间验证 AUC 选型并在完整测试集对比 | [方法](stage3_traditional.md) · [验收](../outputs/reports/stage3_traditional_v1/README.md) · [模型清单](../data/catalog/stage3_traditional_v1.json) |
| s3_03 | 深度模型与优化 | 已完成，比较六组序列模型及传统基线 | [方法](stage3_advanced.md) · [深度模型报告](../outputs/reports/stage3_deep_v1/README.md) |
| s3_04 | 融合与解释 | 已完成，用户隔离的 Stacking、系数、SHAP 和分组错误诊断 | [方法](stage3_advanced.md) · [融合与解释报告](../outputs/reports/stage3_ensemble_v1/README.md) |
| s3_05 | 业务模拟 | 已完成，等预算历史回放、用户分流、周期与收益敏感性 | [方法](stage3_business.md) · [业务报告](../outputs/reports/stage3_business_v1/README.md) · [模型看板](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/) |
| s4_01 | 工程化封装 | 完成，含真实数据重放和已安装 wheel 测试 | [API](stage4/purchase_api.md) · [示例](../examples/purchase_workflow.py) · [机器核验](../outputs/reports/stage4_v1/api_replay.json) |
| s4_02 | 总报告与汇报材料 | 完成，按原模板更新简报，保留两套含备注的演示及 PDF | [简报](stage4/project_brief.docx) · [报告](stage4/project_report.pdf) · [管理汇报](stage4/project_briefing.pptx) · [技术分享](stage4/technical_talk.pptx) |
| s4_03 | 复盘总结 | 完成，问题处理、剩余边界与优先级逐项登记 | [全流程复盘](stage4/retrospective.md) |
| s4_04 | 提交与展示 | 首次发布及公开演示完成，1.0.1 增加离线版 | [版本与路线](stage4/release.md) · [项目展示](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/) |

本次复核按 17 项任务和[双看板九个模块](dashboard_acceptance.md)核对。报告与演示入口见[项目总报告](stage4/project_report.pdf)和[一页简报](stage4/project_brief.pdf)。

## 验收顺序

每个小任务核对真实产物、输入指纹、结果和资源记录；第二阶段起回归上一完整阶段。
代码按AGENTS.md检查，完成差异评审后让feature CI通过，再合入dev/main并核对各自CI。
历史测量保留原值。整理前记录统一保存在 Git 提交 `e8037a7`。

## 已接受的数据边界

非隐私、允许公开分析；平台来源许可编号未独立核实。
微软中国业务按Asia/Shanghai假设，源时间保持原值；金额缺失采用RF代理。
没有曝光、订单、分钟秒或会话标识，不构造相应真实指标；期内无法定节假日，不伪造节日对照。

2026-11-17：2.4增加GitHub Pages在线17视图及CSV导出，补齐人均记录、类目覆盖、周末、商品类目与漏斗分母展示。发布清单见outputs/reports/dashboard_publication_20261117/manifest.json；历史2026-11-15复核保留其测量时点结论。
