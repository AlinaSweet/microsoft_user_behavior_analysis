# 微软商城用户行为分析 · 版本记录

## 1.0.1　复核与复现版

2026 年 12 月 23 日。沿用已冻结的训练与测试口径。此次复核把两种推荐预算分开呈现，并补齐特征追溯、静态筛选和离线核验。历史基线为提交 `e8037a7`。

| 读者要核对的内容 | 本版交付 |
| --- | --- |
| 推荐多少件会改变结论吗？ | [一页简报](project_brief.pdf) 和 [八页总报告](project_report.pdf) 分别比较每人一件与全站前 1%。[Word 简报](project_brief.docx) 保留原模板。 |
| 哪些变量参与预测？ | [Excel 工作簿](../../outputs/reports/stage2/feature_dictionary.xlsx) 收录 445 项定义和 16 个正式输入。测试逐格比对重建结果，另查模板列和输入顺序。 |
| 如何重看分析？ | [行为看板](https://alinasweet.github.io/microsoft_user_behavior_analysis/) 提供 17 组已计算范围。[模型看板](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/) 提供 45 种人群与类目组合。两页也支持[离线阅读](../reproduction.md)。 |
| 如何核实关键数字？ | 用登记的 CSV 运行四窗回测，或只安装接口运行合成数据示例。[复现步骤](../reproduction.md) 列出所需数据、依赖和预期结果。 |
| 能处理多少输入？ | [清洗实测](../../outputs/reports/stage1/stress_cleaning.json) 的 110,312,154 行由同一文件重复九次得到。归并后的键数和导出值通过核验。独立键数增长的场景还需另测。 |
| 去哪里查历史过程材料？ | 37 份已被替代的过程文件可在 [整理前的版本](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/tree/e8037a7392f712357f8306b78adc171a2f82efc6) 查阅。保留的原始测量见[报告索引](../../outputs/reports/README.md)。 |

使用 Python 3.12 和完整开发依赖。在干净克隆中执行以下命令，可校验依赖、运行测试并打包当前成果，输出目录和 ZIP 文件须为新路径。

```bash
python scripts/reproduce.py verify
python scripts/reproduce.py offline --output dashboards.zip
python scripts/verify_purchase_package.py --release-dir dist/release
```

安装包、API 锁定清单、简报、特征表、总报告和两份演示的 PDF 与 PPTX 随校验清单一起生成。真实 CSV、数据库和个人级预测留在本地。两套演示保留首次发布的内容，新的跨日期比较与结论请以本版报告为准。

## 1.0.0　首次交付记录

下文说明首次发布时的验证范围。其原始附件保持不变，在线展示页随主分支更新。

本版交付四阶段项目成果。读者可以浏览两份演示及总报告，工程人员可以安装 wheel，用合成数据跑通购买评分，或使用登记的原始 CSV 从头重建模型与评估。[公开展示入口](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/)

| 交付 | 内容 |
|---|---|
| 4.1 工程包 | Python 3.12。CSV 接入、历史候选和未来标签分别构造、训练、冻结校准及阈值、无标签推断。提供示例、集成测试和安装后运行检查。[API 与示例](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/docs/stage4/purchase_api.md) |
| 4.2 总报告与演示 | 总报告包含数据、方法、七模型指标、时间漂移及业务决策。管理汇报共 6 页，技术分享共 7 页，PPTX 含讲者备注，PDF 可在线阅读。[总报告](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/project_report.pdf) · [项目汇报](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/project_briefing.pdf) · [技术分享](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/technical_talk.pdf) |
| 4.3 复盘 | 对应证据回顾小时重复、未来数据、正例率波动、排序与等预算命中，以及研究到推断的差异，列出后续验收条件。[项目复盘](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/docs/stage4/retrospective.md) |
| 4.4 版本与展示 | Git 标签、版本附件、校验值及面向两类受众的公开异步演示。完整代码可按标签检出，两张看板支持交互演示。[版本页](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/releases/tag/v1.0.0) · [行为看板](https://alinasweet.github.io/microsoft_user_behavior_analysis/) · [模型看板](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/) |

### 两条演示路线

- **项目汇报**。打开管理演示第 3 页，对照 9,367 位用户各选一件商品时的自然命中，然后进入模型看板的「业务实验」。第 6 页给出用户分流、样本量假设和七天随访，适合讨论上线决策。[业务实验](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/#experiment)
- **技术分享**。从第 2 页的时间窗开始，在「时间回测与校准」切换 12 月 9 日和 12 日、原始与校准口径，再运行训练/预测示例并核对机器审计。[滚动回测](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/#ranking-review) · [逐行核验](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/outputs/reports/stage4_v1/api_replay.json)

### 验收与复现

- 登记的 CSV 包含 12,256,906 条事件。对照此前冻结的实现，三个成熟截点共 3,209,732 行的 16 个特征、键、最近事件和标签均一致。1,117,324 条测试预测的原始与校准概率最大绝对差均为 0，分类决策差异为 0。12 月 19 日为 1,216,917 条无标签候选生成分数。[机器审计](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/outputs/reports/stage4_v1/api_replay.json)
- 在干净克隆内安装锁定依赖并运行 `python scripts/reproduce.py verify`。全量重训还需要与数据清单 SHA-256 相同的原始 CSV。版本页提供可安装 wheel、汇报文件和 SHA256SUMS。[三平台安装与重建命令](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/docs/reproduction.md)
- 首次发布时已验证当前日志规模的离线回放。亿级压力、独立非重叠日期的泛化和线上随机实验是后续验证项。[四阶段台账](https://github.com/AlinaSweet/microsoft_user_behavior_analysis/blob/v1.0.0/docs/project_roadmap.md)
