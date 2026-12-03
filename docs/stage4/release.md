# v1.0.0 · 微软商城用户行为分析

本版交付四阶段项目成果。读者可以浏览两份演示及总报告，工程人员可以安装 wheel，用合成数据跑通购买评分，或使用登记的原始 CSV 从头重建模型与评估。[公开展示入口](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/)

| 交付 | 内容 |
|---|---|
| 4.1 工程包 | Python 3.12。CSV 接入、历史候选和未来标签分别构造、训练、冻结校准及阈值、无标签推断。提供示例、集成测试和安装后运行检查。[API 与示例](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/docs/stage4/purchase_api.md) |
| 4.2 总报告与演示 | 总报告包含数据、方法、七模型指标、时间漂移及业务决策。管理汇报共 6 页，技术分享共 7 页，PPTX 含讲者备注，PDF 可在线阅读。[总报告](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/project_report.pdf) · [项目汇报](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/project_briefing.pdf) · [技术分享](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/technical_talk.pdf) |
| 4.3 复盘 | 对应证据回顾小时重复、未来数据、正例率波动、排序与等预算命中，以及研究到推断的差异，列出后续验收条件。[项目复盘](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/docs/stage4/retrospective.md) |
| 4.4 版本与展示 | Git 标签、版本附件、校验值及面向两类受众的公开异步演示。完整代码可按标签检出，两张看板支持交互演示。[版本页](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/releases/tag/v1.0.0) · [行为看板](https://alinasweet.github.io/microsoft_user_behavior_analysis/) · [模型看板](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/) |

## 两条演示路线

- **项目汇报**。打开管理演示第 3 页，对照 9,367 位用户各选一件商品时的自然命中，然后进入模型看板的「业务实验」。第 6 页给出用户分流、样本量假设和七天随访，适合讨论上线决策。[业务实验](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/#experiment)
- **技术分享**。从第 2 页的时间窗开始，在「时间回测与校准」切换 12 月 9 日和 12 日、原始与校准口径，再运行训练/预测示例并核对机器审计。[滚动回测](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/#ranking-review) · [逐行核验](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/outputs/reports/stage4_v1/api_replay.json)

## 验收与复现

- 登记的 CSV 包含 12,256,906 条事件。对照此前冻结的实现，三个成熟截点共 3,209,732 行的 16 个特征、键、最近事件和标签均一致。1,117,324 条测试预测的原始与校准概率最大绝对差均为 0，分类决策差异为 0。12 月 19 日为 1,216,917 条无标签候选生成分数。[机器审计](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/outputs/reports/stage4_v1/api_replay.json)
- 在干净克隆内安装锁定依赖并运行 `python scripts/reproduce.py verify`。全量重训还需要与数据清单 SHA-256 相同的原始 CSV。版本页提供可安装 wheel、汇报文件和 SHA256SUMS。[三平台安装与重建命令](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/docs/reproduction.md)
- 已验证的是当前日志规模的离线回放。亿级压力、独立非重叠日期的泛化和线上随机实验是后续验证项。[四阶段台账](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/docs/project_roadmap.md)
