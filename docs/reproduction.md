# 运行、复现与核验

## 从干净的 Git 克隆开始

已解压带 Git 历史的完整交付包时，可在 `microsoft_user_behavior_analysis` 中直接创建环境，跳过克隆命令。GitHub 的 Download ZIP 只包含文件快照，支持离线看板和四窗回测。完整重建和 Git 历史核验需要 Git 克隆。

安装 Git 和 64 位 Python 3.12。Linux、macOS 和 Windows 在 GitHub Actions 中执行同一验证入口，覆盖依赖、代码规范、传统和序列模型的小数据训练、SHAP 加和、在线看板构建和 Excel 字典导出。这套验证只需仓库里的文件。

macOS 上先用 Homebrew 执行 `brew install libomp` 以安装 OpenMP 运行库。序列模型在 CPU 上训练，锁定的 PyTorch wheel 支持 Apple 芯片的 macOS 14 及以上、x86-64 或 ARM64 的 Linux（glibc 2.28 及以上）和 x64 Windows。Windows 与 Linux 使用 CPU 版 XGBoost。 [PyTorch 安装说明](https://pytorch.org/get-started/locally/)

macOS 或 Linux

```bash
git clone https://github.com/AlinaSweet/microsoft_user_behavior_analysis.git
cd microsoft_user_behavior_analysis
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-deps -r requirements-dev.txt
.venv/bin/python scripts/reproduce.py verify
```

Windows PowerShell

```powershell
git clone https://github.com/AlinaSweet/microsoft_user_behavior_analysis.git
cd microsoft_user_behavior_analysis
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-deps -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts/reproduce.py verify
```

`requirements-api.txt` 锁定安装版购买接口的依赖。`requirements.txt` 在此基础上增加完整研究依赖，`requirements-dev.txt` 再加入质量检查工具。`--no-deps` 限定使用锁定清单，`verify` 检查依赖是否齐全。只使用接口时，可以按[轻量安装示例](stage4/purchase_api.md)运行；静态看板构建使用 Python 3.12 标准库。

仅重建两张在线看板和成果演示页时可以直接用 Python 3.12 运行 `python scripts/reproduce.py pages`。
输出位于 `_site`，可用 `python -m http.server --bind 127.0.0.1 --directory _site 8000` 预览。

## 只复现关键业务判断

四窗回测只需 Python 3.12 和 API 加 XGBoost 的锁定依赖。脚本检查原始指纹并按冻结参数训练，分别核对全站前 1% 与每人一件的预算结果。测试和核算均不需要上传数据。

```bash
python -m pip install --no-deps -r requirements-decisions.txt
python scripts/reproduce.py decisions --csv /path/to/user_behavior.csv
```

四个日期的规则命中数应为 435、476、516、734，XGBoost 对应 402、427、488、626。12 月 9 日全站前 1% 使用 11,174 个位置，748 对随后成交。

## 受限环境与压力复核

常规测试使用真实 Dask 进程和本地 HTTP。只有在本机禁止绑定回环端口时，可在命令前设置 `UBA_PORTABLE_TESTS=1`。检测到端口权限错误才会跳过对应测试，CI 不接受此降级。缓存按运行模式分隔。清洗阶段可用 `UBA_SERIAL_CLEANING=1` 改为逐块串行处理，仍保留校验与全局归并。

```bash
PYTHONPATH=src UBA_SERIAL_CLEANING=1 python scripts/stress_cleaning.py --csv /path/to/user_behavior.csv
```

压力脚本在临时目录连续写入九份已登记的 CSV，只保留一份表头，合计 110,312,154 条记录。检验流式读取、跨分区合并与输出一致性。重复数据不增加独立用户、商品和键的规模。请为临时副本、分块结果和 SQLite 留出磁盘空间。

**本次实测**　串行校验 552 个分块，每块最多 200,000 条。清洗及校验共用时 1,969.7 秒，主进程按阶段采样的最高常驻内存为 336.3 MiB，短时峰值可能更高。按历史四元组规则归并后保留 6,213,379 个键，输出逐值一致。没有无效行或冲突键。[测量记录](../outputs/reports/stage1/stress_cleaning.json) 不含输入构造耗时。下游真实业务分析仍使用全部 12,256,906 条有效记录。

## 从原始 CSV 重建四阶段的计算结果

团队提供 [数据清单](../data/catalog/user_behavior_raw.json) 对应的原始 CSV 后，可以重建全量结果。命令校验字节数和 SHA-256，再在独立的新目录克隆当前提交并复制原始 CSV。完整运行需要足够磁盘保存 SQLite、Parquet 和模型中间结果，建议预留至少 30 GB。

重绘中文静态图表时，Matplotlib 从系统已安装的中文字体中选择。缺少中文字体的环境可以安装 Noto Sans CJK SC。

在上述虚拟环境中执行，或将 `python` 替换为上面对应平台的虚拟环境解释器。

```text
python scripts/reproduce.py full --csv "原始 user_behavior.csv 的路径" --destination ".cache/reproduced"
```

命令依次重建清洗、数据库、SQL、EDA、特征、标签、矩阵及其验收。后续从本次生成的 3.1 时间样本开始，执行 3.2 传统模型、3.3 序列模型、3.4 融合解释和 3.5 业务模拟。第二阶段还会计算冻结特征跨截点稳定性。新版本的验收和字典位于新克隆的 `outputs/reproduction`。大型数据和模型位于新克隆的 `data`。冻结的旧报告可按其记录的提交追溯，运行性能和二进制产物的字节指纹随平台与运行环境变化。

重建随后复核 3.1 不平衡策略与滚动排序，并从同一份原始 CSV 独立重训第四阶段的可安装自然基线。`outputs/reproduction/stage4_api_replay.json` 给出三套成熟样本逐键比对、测试概率与决策差异，以及最后无标签截点的评分行数。演示材料随版本分发，可在 `_site/delivery/` 浏览。[接口与独立安装示例](stage4/purchase_api.md) · [冻结重放结果](../outputs/reports/stage4_v1/api_replay.json)

**逐项比对**　先检查样本键、标签、特征和筛选状态，再比较指标。第二阶段分批逻辑回归从 1.0.1 起固定每个分区内的行序，并以单线程计算训练集的中位数及缩放参数。归档的实验指标保留原始值，重训不保证与旧版完全相同，详见[训练顺序与复算差异](feature_validation.md)。

## 离线看板与时段复核

运行 `python scripts/reproduce.py offline --output dashboards.zip`。解压整个文件夹后双击 `index.html`，无需本地端口。数据来自与 Pages 相同的已核验汇总。离线版保留 17 个行为视图和 45 个模型范围，自由查询原始数据仍需本地服务。

重建完整历史事件后，在有原始 Parquet 的仓库运行 `PYTHONPATH=src python scripts/rebuild_hourly.py --output .cache/hourly.json`。脚本核对每个筛选的严格漏斗与全量统计。与 `outputs/reports/dashboard_publication_20261117/hourly.json` 比较，可以检查每个时段的分母、严格购买和同小时购买。

## 分阶段运行和复核

以下工程脚本使用 Bash 包装器。若直接用 Python 调用各阶段脚本，请将 `PYTHONPATH` 指向当前仓库的 `src`。原始 CSV 可从 `data/raw/user_behavior.csv` 或 `USER_BEHAVIOR_CSV` 接入。

| 内容 | 入口 |
|---|---|
| 环境/资源 | bash scripts/run_project.sh check；benchmark |
| 清洗/预处理历史基线 | bash scripts/run_project.sh clean；preprocess；具体参数见各方法文档 |
| 数据库 | bash scripts/run_project.sh database，参数见sqlite_analysis.md |
| SQL | PYTHONPATH=src .venv/bin/python scripts/run_sql_analysis.py |
| 全记录特征 | PYTHONPATH=src .venv/bin/python scripts/run_features.py --phase all |
| 预拼接审计 | scripts/audit_wide_features.py，参数见prejoined_features.md |
| 对级标签与第一轮筛选 | scripts/run_feature_validation.py，参数见feature_validation.md |
| 3.1 样本划分与不平衡对照 | scripts/run_stage3_sampling.py，参数见[样本构建](stage3_sampling.md) |
| 3.2 传统模型与参数调优 | scripts/run_traditional_models.py，参数见[传统模型](stage3_traditional.md) |
| 3.3 序列模型及 3.4 融合解释 | scripts/run_stage3_advanced.py，参数见[序列建模与融合](stage3_advanced.md) |
| 3.1–3.5 排序与校准复核 | `python scripts/review_temporal_ranking.py --output outputs/reproduction/ranking_check`，使用 3.1–3.4 已登记的本地模型和逐小时事件。与其他项目脚本相同，运行时设置 `PYTHONPATH=src`。 |
| 3.5 历史政策回放、A/B 样本量及模型看板 | scripts/run_stage3_business.py，参数见[模拟与看板](stage3_business.md) |
| 2.3 冻结特征稳定性 | scripts/audit_feature_stability.py，见[稳定性专项](../outputs/reports/stage2_stability_v1/README.md) |
| 当前新增预处理/实验/报告/重放 | PYTHONPATH=src .venv/bin/python scripts/run_stage2_completion.py --phase all |
| 本地交互EDA | bash scripts/run_eda_dashboard.sh |
| GitHub在线EDA | https://alinasweet.github.io/microsoft_user_behavior_analysis/ |
| 在线模型评估 | https://alinasweet.github.io/microsoft_user_behavior_analysis/model/ |
| 生成静态发布目录 | python scripts/reproduce.py pages |
| 全部代码检查 | python scripts/reproduce.py verify |

不同版本必须复制对应config并设置全新的输出目录/catalog，然后用--config指定。
已登记当前版本不允许原地重建；流水线拒绝覆盖，避免改写测试结果或历史证据。
第二阶段新流程顺序为prepare→experiments→reports→audit；报告读取data/summaries/eda_support_v1的冻结补充证据。
分组相关性用最多100,000条训练候选的确定性样本；模型训练与矩阵/预测核验覆盖完整候选。
补充证据CSV与feature_evidence.json来自已验收全量EDA，manifest给出来源提交与SHA；它们不参与模型拟合。

用锁定的 Python 环境从当前 JSON 导出 Excel，指定新的输出路径。

```text
python scripts/export_feature_dictionary.py --output .cache/feature_dictionary.xlsx
```

第一阶段新复核须使用未存在目录：

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_stage1.py \
  --output-dir outputs/reports/stage1_audit_YYYYMMDD_NN
```

完整数据控制：scripts/audit_current_data.py；原特征工件：scripts/audit_feature_delivery.py。
它们不改变原CSV、特征数值或标签；新输出与当前catalog指纹有变更时必须登记为新版本。
