# 微软商城用户行为分析与七天购买预测

**如果每人只推荐一件商品，建议保留加购优先规则。** 在 2025 年 12 月 9 日的 9,367 名候选用户中，规则命中 435 人，XGBoost 命中 402 人。允许同一用户占多个位置时，XGBoost 全站前 1% 的 11,174 对候选中有 748 对随后购买。两个问题的名额限制不同。历史命中也无法直接衡量营销增量。

[一页简报](docs/stage4/project_brief.pdf) · [可编辑简报](docs/stage4/project_brief.docx) · [八页总报告](docs/stage4/project_report.pdf) · [特征表](outputs/reports/stage2/feature_dictionary.xlsx) · [双看板验收](docs/dashboard_acceptance.md) · [17 项任务台账](docs/project_roadmap.md)

[浏览行为看板](https://alinasweet.github.io/microsoft_user_behavior_analysis/) · [比较模型](https://alinasweet.github.io/microsoft_user_behavior_analysis/model/) · [演示材料](https://alinasweet.github.io/microsoft_user_behavior_analysis/delivery/) · [版本记录](docs/stage4/release.md)

## 从哪开始

| 目的 | 入口 | 需要原始日志 |
| --- | --- | --- |
| 了解业务判断和局限 | [总报告正文](docs/stage4/project_report.md) · [模型评估依据](outputs/reports/stage3_model_assessment_v1/README.md) | 否 |
| 查看特征与模型列顺序 | [特征字典说明](docs/feature_dictionary.md) · [正式清单](data/catalog/stage3_samples_v1.json) | 否 |
| 运行行为和模型看板 | [看板大纲](docs/requirements/dashboard_outline.pdf) · [静态生成脚本](scripts/build_dashboard_site.py) | 否 |
| 试用预测接口 | [API 文档](docs/stage4/purchase_api.md) · [合成数据示例](examples/purchase_workflow.py) | 否 |
| 从 CSV 训练模型、核对命中数和重建中间表 | [复现说明](docs/reproduction.md) · [来源与使用范围](data/catalog/data_provenance.json) | 是 |
| 准备汇报 | [业务演示](docs/stage4/project_briefing.pptx) · [技术分享](docs/stage4/technical_talk.pptx) | 否 |

## 本地快速查看

使用 64 位 Python 3.12。以下命令在仓库根目录运行，无需安装第三方包。

**离线阅读**　运行 `python3.12 scripts/reproduce.py offline --output dashboards.zip`，完整解压后打开 `index.html`。两个看板、报告和特征表都能在本机访问。

**本地服务**　需要通过 HTTP 预览静态站点时运行以下命令。

```bash
python3.12 scripts/reproduce.py pages
python3.12 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

访问[本地看板](http://127.0.0.1:8000/)。首页有 17 组行为范围，模型页有 45 组人群与类目组合。建站会检查每个快照的指纹和人数。原始数据和个人级预测不进入公开站点。

## 选择复现范围

以下是 macOS 和 Linux 的开发环境配置。macOS 的树模型需要 OpenMP。Windows 配置和分阶段命令见[完整指引](docs/reproduction.md)。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --no-deps -r requirements-dev.txt
python scripts/reproduce.py verify
```

只运行四窗 XGBoost 回测时，新环境可改装 `requirements-decisions.txt`。它包含预测 API 的运行依赖及本系统对应的 XGBoost。开发环境已包含这些依赖。

```bash
python scripts/reproduce.py decisions --csv /path/to/user_behavior.csv
python scripts/reproduce.py full --csv /path/to/user_behavior.csv --destination ../intern-rebuild
```

`decisions` 重新拟合 XGBoost，核对四个截点的排序和等预算命中结果。`full` 需要完整 Git 克隆，从当前提交创建独立副本，目标目录必须尚不存在。源文件按登记的字节数和 SHA-256 校验。仓库不附带真实日志。

## 读数边界

- 2025 年 11 月 18 日至 12 月 18 日共 12,256,906 条记录，覆盖 10,000 名用户。日志只精确到小时。严格时序漏斗要求相邻步骤出现在更晚的小时。
- 第二阶段的 445 项定义包括 207 个保留标量、232 个排除标量和 6 项独立序列输入。第三阶段表格模型另有 16 个七天字段，顺序见工作簿第二张表。
- 12 月 19 日有 1,216,917 对候选，后续标签尚未观测。四个滚动测试窗口均含 12 月 12 日，相邻窗口共享六天。
- [清洗压力测试](outputs/reports/stage1/stress_cleaning.json) 将同一份日志重复九次，共 110,312,154 行。它验证了跨分区归并，独立用户和商品数保持不变。
- 无真实曝光、金额、会话退出和注册信息。浏览量、行为价值和训练是否见过均为代理口径。需要随机试验才能判断线上增量。

## 仓库与证据

[项目结构](docs/repository_map.md) · [文件清单](docs/file_inventory.csv) · [数据管理](docs/data_management.md) · [业务口径](docs/business_conventions.md) · [结果索引](outputs/reports/README.md) · [项目要求](docs/requirements/project_brief.pdf) · [开发规范](AGENTS.md)

原有 v1.0.0 版本和演示材料保持原样。历史测量结果可追溯至原提交。运行 `git config core.hooksPath .githooks` 安装钩子，使用 `bash scripts/check_quality.sh` 核对改动。
