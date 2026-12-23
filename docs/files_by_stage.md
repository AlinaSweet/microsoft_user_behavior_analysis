# 按阶段查找文件

当前分支包含 610 个版本文件。每个文件只列一次。查找导入关系和上游证据请使用[文件与依赖清单](file_inventory.csv)。[任务台账](project_roadmap.md)说明完成情况和适用边界。

| 阶段 | 任务 | 文件数 |
| --- | --- | ---: |
| 第一阶段 | [1.1 工程化环境与版本管理搭建](#s1_01) | 77 |
| 第一阶段 | [1.2 领域文献调研与技术栈储备](#s1_02) | 10 |
| 第一阶段 | [1.3 数据加载与全流程清洗](#s1_03) | 42 |
| 第一阶段 | [1.4 数据预处理与中间表构建](#s1_04) | 20 |
| 第二阶段 | [2.1 SQLite数据库搭建与SQL基础分析](#s2_01) | 37 |
| 第二阶段 | [2.2 全维度特征体系构建](#s2_02) | 56 |
| 第二阶段 | [2.3 特征预处理与有效性验证](#s2_03) | 89 |
| 第二阶段 | [2.4 多维度探索性数据分析](#s2_04) | 95 |
| 阶段验收 | [前三阶段综合验收与结果导航](#acceptance) | 16 |
| 第三阶段 | [3.1 样本构建与数据集划分](#s3_01) | 31 |
| 第三阶段 | [3.2 传统机器学习模型构建与调优](#s3_02) | 16 |
| 第三阶段 | [3.3 深度学习模型构建与优化](#s3_03) | 15 |
| 第三阶段 | [3.4 模型融合与可解释性分析](#s3_04) | 17 |
| 第三阶段 | [3.5 业务落地模拟与模型看板](#s3_05) | 64 |
| 第四阶段 | [4.1 代码工程化封装](#s4_01) | 12 |
| 第四阶段 | [4.2 项目文档与汇报材料](#s4_02) | 9 |
| 第四阶段 | [4.3 项目复盘与总结](#s4_03) | 1 |
| 第四阶段 | [4.4 成果提交与展示](#s4_04) | 3 |

<a id="s1_01"></a>
## 1.1 工程化环境与版本管理搭建

| 路径 | 用途 |
| --- | --- |
| [.editorconfig](../.editorconfig) | 统一缩进、编码、换行和文件末尾规则。 |
| [.flake8](../.flake8) | 配置静态风格检查及规则例外。 |
| [.gitattributes](../.gitattributes) | 定义文本换行和二进制文件的Git处理方式。 |
| [.githooks/pre-commit](../.githooks/pre-commit) | 在提交前执行本地质量检查。 |
| [.githooks/pre-push](../.githooks/pre-push) | 在推送前执行本地质量检查。 |
| [.github/workflows/pages.yml](../.github/workflows/pages.yml) | Quality通过后自动构建并发布对应main提交的GitHub Pages看板。 |
| [.github/workflows/quality.yml](../.github/workflows/quality.yml) | 在GitHub自动安装锁定依赖并执行完整质量检查。 |
| [.gitignore](../.gitignore) | 排除大数据、本机环境、缓存和个人资料。 |
| [.python-version](../.python-version) | 固定本项目Python主次版本。 |
| [AGENTS.md](../AGENTS.md) | 记录编码、分层、数据、版本管理与验收的持续执行规范。 |
| [README.md](../README.md) | 项目结论、交付文件、原始数据边界及最短复现路径。 |
| [configs/audit.yaml](../configs/audit.yaml) | 配置独立审计的数据路径和资源。 |
| [configs/dask.yaml](../configs/dask.yaml) | 配置worker、线程、分块与内存预算。 |
| [data/catalog/current_datasets.json](../data/catalog/current_datasets.json) | 集中指定当前使用的各数据版本与入口。 |
| [data/interim/.gitkeep](../data/interim/.gitkeep) | 使该预留空目录可以被Git记录；本身不包含业务数据。 |
| [data/processed/.gitkeep](../data/processed/.gitkeep) | 使该预留空目录可以被Git记录；本身不包含业务数据。 |
| [data/raw/.gitkeep](../data/raw/.gitkeep) | 使该预留空目录可以被Git记录；本身不包含业务数据。 |
| [docs/coding_standard_adoption.md](../docs/coding_standard_adoption.md) | 把原始编码规范映射到本项目的工具与检查规则。 |
| [docs/data_management.md](../docs/data_management.md) | 规定原始数据、版本产物、清单和Git同步范围。 |
| [docs/file_inventory.csv](../docs/file_inventory.csv) | 提供与逐文件导航一致、可筛选的完整文件和直接依赖清单。 |
| [docs/files_by_stage.md](../docs/files_by_stage.md) | 按任务列出所有 Git 路径和主要用途。 |
| [docs/project_roadmap.md](../docs/project_roadmap.md) | 按原大纲17个任务登记完成状态、证据和后续验收。 |
| [docs/repository_map.md](../docs/repository_map.md) | 说明阶段、物理目录、分层代码和数据依赖的关系。 |
| [docs/reproduction.md](../docs/reproduction.md) | 提供从环境到数据、特征、EDA和验收的完整复现命令。 |
| [docs/requirements/project_brief.pdf](../docs/requirements/project_brief.pdf) | 保存四阶段17项任务与交付定义的原始项目大纲。 |
| [docs/stage1_completion.md](../docs/stage1_completion.md) | 汇总第一阶段工程管理和基础产物说明。 |
| [docs/standards/coding_standard.pdf](../docs/standards/coding_standard.pdf) | 保存编码规范原文，作为项目规则的依据。 |
| [outputs/reports/coding_standard_data_validation.json](../outputs/reports/coding_standard_data_validation.json) | 应用编码规范前后数据未被改写的核对。 |
| [outputs/reports/engineering_benchmark.json](../outputs/reports/engineering_benchmark.json) | 分块读取、内存与工程资源的原始实测记录。 |
| [outputs/reports/engineering_benchmark.md](../outputs/reports/engineering_benchmark.md) | 分块读取、内存与工程资源的原始实测记录。 |
| [outputs/reports/environment_check.json](../outputs/reports/environment_check.json) | 环境版本、资源和实际运行检查结果。 |
| [pyproject.toml](../pyproject.toml) | 配置Python包、依赖声明及格式、类型、静态分析工具。 |
| [requirements-api.in](../requirements-api.in) | 声明购买预测接口直接依赖。 |
| [requirements-api.txt](../requirements-api.txt) | 锁定轻量接口的直接及传递依赖。 |
| [requirements-decisions.in](../requirements-decisions.in) | 声明独立回测所需的直接依赖。 |
| [requirements-decisions.txt](../requirements-decisions.txt) | 锁定回测 API 和 XGBoost。 |
| [requirements-dev.in](../requirements-dev.in) | 列出开发、测试和质量工具的直接依赖。 |
| [requirements-dev.txt](../requirements-dev.txt) | 锁定运行与开发依赖的精确版本。 |
| [requirements.in](../requirements.in) | 声明完整研究环境的直接依赖。 |
| [requirements.txt](../requirements.txt) | 锁定运行时依赖的精确版本。 |
| [scripts/check_quality.py](../scripts/check_quality.py) | 执行规范、格式、类型、静态分析、测试与Git政策检查。 |
| [scripts/check_quality.sh](../scripts/check_quality.sh) | 设置缓存及Python路径后启动质量检查。 |
| [scripts/reproduce.py](../scripts/reproduce.py) | 分发静态看板、干净克隆核验、四窗回放及全流程重建命令。 |
| [scripts/run_project.sh](../scripts/run_project.sh) | 统一设置项目路径和运行环境后调用命令接口。 |
| [scripts/setup_environment.sh](../scripts/setup_environment.sh) | 建立虚拟环境并安装锁定依赖。 |
| [src/user_behavior_analysis/__init__.py](../src/user_behavior_analysis/__init__.py) | 声明该目录为Python包，并说明该层的责任。 |
| [src/user_behavior_analysis/__main__.py](../src/user_behavior_analysis/__main__.py) | 支持python -m形式的统一命令入口。 |
| [src/user_behavior_analysis/api/__init__.py](../src/user_behavior_analysis/api/__init__.py) | 声明该目录为Python包，并说明该层的责任。 |
| [src/user_behavior_analysis/api/cli.py](../src/user_behavior_analysis/api/cli.py) | 接收环境检查、基准、源登记、清洗与预处理等命令参数。 |
| [src/user_behavior_analysis/artifacts.py](../src/user_behavior_analysis/artifacts.py) | 提供产物登记与Git文件检查的兼容导入接口。 |
| [src/user_behavior_analysis/common/__init__.py](../src/user_behavior_analysis/common/__init__.py) | 声明该目录为Python包，并说明该层的责任。 |
| [src/user_behavior_analysis/common/coding_rules.py](../src/user_behavior_analysis/common/coding_rules.py) | 补充检查编码规范中格式工具不能完整覆盖的规则。 |
| [src/user_behavior_analysis/common/constants.py](../src/user_behavior_analysis/common/constants.py) | 集中定义项目路径和资源边界常量。 |
| [src/user_behavior_analysis/common/exceptions.py](../src/user_behavior_analysis/common/exceptions.py) | 定义配置、资源及数据校验的明确异常类型。 |
| [src/user_behavior_analysis/common/local_cache.py](../src/user_behavior_analysis/common/local_cache.py) | 约束SQLite排序、聚合临时文件保存在项目缓存目录。 |
| [src/user_behavior_analysis/common/utils.py](../src/user_behavior_analysis/common/utils.py) | 提供流式SHA-256、时间记录和受限路径写入工具。 |
| [src/user_behavior_analysis/config.py](../src/user_behavior_analysis/config.py) | 读取YAML，校验路径、worker与资源参数。 |
| [src/user_behavior_analysis/dao/__init__.py](../src/user_behavior_analysis/dao/__init__.py) | 声明该目录为Python包，并说明该层的责任。 |
| [src/user_behavior_analysis/dao/artifact_repository.py](../src/user_behavior_analysis/dao/artifact_repository.py) | 持久化产物清单并检查Git文件大小、位置与跟踪政策。 |
| [src/user_behavior_analysis/dao/report_repository.py](../src/user_behavior_analysis/dao/report_repository.py) | 保存工程基准证据和测量元数据。 |
| [src/user_behavior_analysis/models/__init__.py](../src/user_behavior_analysis/models/__init__.py) | 声明该目录为Python包，并说明该层的责任。 |
| [src/user_behavior_analysis/models/config_models.py](../src/user_behavior_analysis/models/config_models.py) | 定义环境与资源配置的数据结构。 |
| [src/user_behavior_analysis/models/report_models.py](../src/user_behavior_analysis/models/report_models.py) | 定义运行、基准与数据登记报告结构。 |
| [src/user_behavior_analysis/runtime.py](../src/user_behavior_analysis/runtime.py) | 保持既有运行时导入接口，转交分层实现。 |
| [src/user_behavior_analysis/service/__init__.py](../src/user_behavior_analysis/service/__init__.py) | 声明该目录为Python包，并说明该层的责任。 |
| [src/user_behavior_analysis/service/benchmark.py](../src/user_behavior_analysis/service/benchmark.py) | 测量有界CSV读取的资源使用，不外推全文件速度。 |
| [src/user_behavior_analysis/service/environment.py](../src/user_behavior_analysis/service/environment.py) | 验证实际依赖、Python版本与运行资源。 |
| [src/user_behavior_analysis/service/runtime.py](../src/user_behavior_analysis/service/runtime.py) | 按核数、内存预算和配置启动真实Dask worker。 |
| [tests/__init__.py](../tests/__init__.py) | 使测试目录可被自动发现并按包导入。 |
| [tests/integration/__init__.py](../tests/integration/__init__.py) | 使测试目录可被自动发现并按包导入。 |
| [tests/integration/test_workers.py](../tests/integration/test_workers.py) | 验证真实Dask进程和资源限制。 |
| [tests/loopback.py](../tests/loopback.py) | 受限开发环境下检测回环端口，CI 保持严格验证。 |
| [tests/unit/__init__.py](../tests/unit/__init__.py) | 使测试目录可被自动发现并按包导入。 |
| [tests/unit/test_cli.py](../tests/unit/test_cli.py) | 验证命令输出、失败状态和错误日志。 |
| [tests/unit/test_coding_rules.py](../tests/unit/test_coding_rules.py) | 验证自定义编码规范检查规则。 |
| [tests/unit/test_local_cache.py](../tests/unit/test_local_cache.py) | 验证项目内SQLite临时路径。 |
| [tests/unit/test_stage1.py](../tests/unit/test_stage1.py) | 验证源登记、内存与Git产物政策。 |

<a id="s1_02"></a>
## 1.2 领域文献调研与技术栈储备

| 路径 | 用途 |
| --- | --- |
| [docs/research/README.md](../docs/research/README.md) | 研究材料导航与阅读顺序。 |
| [docs/research/experiment_plan.md](../docs/research/experiment_plan.md) | 记录研究阶段的模型与验证设计。 |
| [docs/research/feature_engineering_plan.md](../docs/research/feature_engineering_plan.md) | 记录研究阶段提出的特征工程方案。 |
| [docs/research/literature_review.md](../docs/research/literature_review.md) | 整理5篇论文的方法、核心思想与适用边界。 |
| [docs/research/references.bib](../docs/research/references.bib) | 提供可引用的BibTeX文献条目。 |
| [docs/research/references.json](../docs/research/references.json) | 结构化记录文献来源、版本和核对信息。 |
| [docs/research/tech_stack_comparison.md](../docs/research/tech_stack_comparison.md) | 比较Spark、Dask及模型方案，区分理论比较与实测。 |
| [outputs/reports/stage1_step2_audit.json](../outputs/reports/stage1_step2_audit.json) | 文献、技术比较和方案完整性的研究验收。 |
| [outputs/reports/stage1_step2_audit.md](../outputs/reports/stage1_step2_audit.md) | 文献、技术比较和方案完整性的研究验收。 |
| [outputs/reports/stage1_step2_research.md](../outputs/reports/stage1_step2_research.md) | 第一阶段研究工作的阶段成果说明。 |

<a id="s1_03"></a>
## 1.3 数据加载与全流程清洗

| 路径 | 用途 |
| --- | --- |
| [configs/cleaning.json](../configs/cleaning.json) | 配置字段校验、历史清洗版本和输出。 |
| [configs/duplicate_policy.json](../configs/duplicate_policy.json) | 登记有效记录保留及高频排查政策。 |
| [data/catalog/clean_v1.json](../data/catalog/clean_v1.json) | 登记历史归并事件及全部有效记录等清洗产物。 |
| [data/catalog/data_provenance.json](../data/catalog/data_provenance.json) | 结构化登记数据使用声明与合规信息。 |
| [data/catalog/duplicate_review_20261024.json](../data/catalog/duplicate_review_20261024.json) | 登记客户小时频数与重复值保留政策的证据。 |
| [data/catalog/user_behavior_raw.json](../data/catalog/user_behavior_raw.json) | 记录只读原始CSV的路径、结构、行数和指纹。 |
| [data/catalog/validated_records_v1.json](../data/catalog/validated_records_v1.json) | 登记当前保留全部有效原始记录的数据入口。 |
| [docs/business_conventions.md](../docs/business_conventions.md) | 定义地区、时区、缺失金额等业务口径与代理指标边界。 |
| [docs/cleaning_rules.md](../docs/cleaning_rules.md) | 说明加载、有效性校验、异常诊断与历史清洗流程。 |
| [docs/data_provenance.md](../docs/data_provenance.md) | 记录数据来源声明、使用范围与可核实程度。 |
| [docs/duplicate_policy.md](../docs/duplicate_policy.md) | 明确保留有效记录、双计数与>90条只标记的处理规则。 |
| [outputs/reports/duplicate_review_20261024/README.md](../outputs/reports/duplicate_review_20261024/README.md) | 1.3 数据加载与全流程清洗的成果导航、结果说明和证据入口。 |
| [outputs/reports/duplicate_review_20261024/analysis_notes.md](../outputs/reports/duplicate_review_20261024/analysis_notes.md) | 解释重复频数、业务含义与保留策略。 |
| [outputs/reports/duplicate_review_20261024/behavior_dedup_impact.csv](../outputs/reports/duplicate_review_20261024/behavior_dedup_impact.csv) | 分行为比较原记录与不同四元组的计数差异。 |
| [outputs/reports/duplicate_review_20261024/high_frequency_user_hours.csv](../outputs/reports/duplicate_review_20261024/high_frequency_user_hours.csv) | 每用户每小时超过90条的待核查清单。 |
| [outputs/reports/duplicate_review_20261024/key_occurrences.csv](../outputs/reports/duplicate_review_20261024/key_occurrences.csv) | 同一用户商品行为小时四元组的出现频数。 |
| [outputs/reports/duplicate_review_20261024/key_occurrences_by_behavior.png](../outputs/reports/duplicate_review_20261024/key_occurrences_by_behavior.png) | 分行为四元组重复频数分布，可直接查看或插入报告。 |
| [outputs/reports/duplicate_review_20261024/user_hour_bins.csv](../outputs/reports/duplicate_review_20261024/user_hour_bins.csv) | 客户小时操作次数的区间频数与占比。 |
| [outputs/reports/duplicate_review_20261024/user_hour_distribution.png](../outputs/reports/duplicate_review_20261024/user_hour_distribution.png) | 客户小时操作次数分布，可直接查看或插入报告。 |
| [outputs/reports/duplicate_review_20261024/user_hour_distribution.xlsx](../outputs/reports/duplicate_review_20261024/user_hour_distribution.xlsx) | 客户小时分箱、精确频数和重复值敏感性工作簿。 |
| [outputs/reports/duplicate_review_20261024/user_hour_distribution_table.png](../outputs/reports/duplicate_review_20261024/user_hour_distribution_table.png) | 客户小时分箱表图，可直接查看或插入报告。 |
| [outputs/reports/duplicate_review_20261024/user_hour_exact.csv](../outputs/reports/duplicate_review_20261024/user_hour_exact.csv) | 每个精确客户小时次数的频数。 |
| [outputs/reports/duplicate_review_20261024/verification.json](../outputs/reports/duplicate_review_20261024/verification.json) | 客户小时分布的全量控制、源记录抽核和文件未变证明。 |
| [outputs/reports/stage1/predecessor_cleaning_audit.json](../outputs/reports/stage1/predecessor_cleaning_audit.json) | 前序清洗的独立验收结果。 |
| [outputs/reports/stage1/stress_cleaning.json](../outputs/reports/stage1/stress_cleaning.json) | 记录重复输入压力测试及数据边界。 |
| [outputs/reports/stage1_step3/README.md](../outputs/reports/stage1_step3/README.md) | 1.3 数据加载与全流程清洗的成果导航、结果说明和证据入口。 |
| [outputs/reports/stage1_step3/audit.json](../outputs/reports/stage1_step3/audit.json) | 验收结果、检查项及通过状态。 |
| [outputs/reports/stage1_step3/quality.json](../outputs/reports/stage1_step3/quality.json) | 当时运行的规范、测试与类型检查结果。 |
| [scripts/audit_cleaning.py](../scripts/audit_cleaning.py) | 独立复核完整清洗及前序工程证据。 |
| [scripts/stress_cleaning.py](../scripts/stress_cleaning.py) | 在单独目录对九份相同原始记录执行清洗和完整性校验。 |
| [src/user_behavior_analysis/common/event_values.py](../src/user_behavior_analysis/common/event_values.py) | 按业务值计算事件摘要，校验类型转换前后是否一致。 |
| [src/user_behavior_analysis/dao/cleaning_repository.py](../src/user_behavior_analysis/dao/cleaning_repository.py) | 以磁盘关系保存全量有效记录及四元组统计，分批导出Parquet。 |
| [src/user_behavior_analysis/dao/source_repository.py](../src/user_behavior_analysis/dao/source_repository.py) | 定位只读CSV，登记文件并读取原值样本。 |
| [src/user_behavior_analysis/models/cleaning_models.py](../src/user_behavior_analysis/models/cleaning_models.py) | 定义清洗请求、分区证据和质量结果的数据结构。 |
| [src/user_behavior_analysis/service/anomaly_audit.py](../src/user_behavior_analysis/service/anomaly_audit.py) | 独立重算用户活跃频数、IQR与3σ阈值。 |
| [src/user_behavior_analysis/service/cleaning.py](../src/user_behavior_analysis/service/cleaning.py) | 编排分块并行校验、全局记录保存和清洗报告。 |
| [src/user_behavior_analysis/service/cleaning_integrity.py](../src/user_behavior_analysis/service/cleaning_integrity.py) | 逐值核对导出事件和磁盘全局关系。 |
| [src/user_behavior_analysis/service/data_quality.py](../src/user_behavior_analysis/service/data_quality.py) | 统计全局完整性、一致性、四元组与异常活跃频数。 |
| [src/user_behavior_analysis/service/dataset_audit.py](../src/user_behavior_analysis/service/dataset_audit.py) | 使用独立Dask归约审计全部Parquet事件。 |
| [src/user_behavior_analysis/service/validation.py](../src/user_behavior_analysis/service/validation.py) | 校验源记录字段、标识、行为和时间，不改写原始CSV。 |
| [tests/integration/test_cleaning_pipeline.py](../tests/integration/test_cleaning_pipeline.py) | 验证隔离CSV经过公开清洗命令的端到端结果。 |
| [tests/unit/test_cleaning.py](../tests/unit/test_cleaning.py) | 验证字段有效性与全局四元组统计。 |

<a id="s1_04"></a>
## 1.4 数据预处理与中间表构建

| 路径 | 用途 |
| --- | --- |
| [configs/preprocessing.json](../configs/preprocessing.json) | 配置类型压缩、Parquet和基础聚合。 |
| [data/catalog/base_raw_v2.json](../data/catalog/base_raw_v2.json) | 登记当前全部记录事件、四元组频数和基础聚合。 |
| [data/catalog/base_v1.json](../data/catalog/base_v1.json) | 登记旧归并口径压缩事件与三维基础聚合，仅作历史对照。 |
| [docs/preprocessing_rules.md](../docs/preprocessing_rules.md) | 说明字段压缩、Parquet、三维聚合与等价性验收。 |
| [outputs/reports/stage1/preprocessing_audit.json](../outputs/reports/stage1/preprocessing_audit.json) | 事件压缩和全部基础聚合的验收结果。 |
| [outputs/reports/stage1_step4/README.md](../outputs/reports/stage1_step4/README.md) | 1.4 数据预处理与中间表构建的成果导航、结果说明和证据入口。 |
| [outputs/reports/stage1_step4/audit.json](../outputs/reports/stage1_step4/audit.json) | 验收结果、检查项及通过状态。 |
| [outputs/reports/stage1_step4/predecessor_cleaning_audit.json](../outputs/reports/stage1_step4/predecessor_cleaning_audit.json) | 前序清洗的独立验收结果。 |
| [outputs/reports/stage1_step4/preprocessing.json](../outputs/reports/stage1_step4/preprocessing.json) | 已拟合转换、输出文件和完整数据指纹。 |
| [scripts/audit_preprocessing.py](../scripts/audit_preprocessing.py) | 独立复核事件压缩、全部聚合单元及前序清洗。 |
| [src/user_behavior_analysis/dao/dataset_repository.py](../src/user_behavior_analysis/dao/dataset_repository.py) | 校验已登记数据指纹，以有界Arrow批次读取Parquet。 |
| [src/user_behavior_analysis/dao/preprocessing_repository.py](../src/user_behavior_analysis/dao/preprocessing_repository.py) | 构建磁盘支持的用户、商品、时间聚合关系。 |
| [src/user_behavior_analysis/models/preprocessing_models.py](../src/user_behavior_analysis/models/preprocessing_models.py) | 定义类型转换、数据集和预处理证据结构。 |
| [src/user_behavior_analysis/service/aggregate_audit.py](../src/user_behavior_analysis/service/aggregate_audit.py) | 用独立Dask聚合逐单元核对三维中间表。 |
| [src/user_behavior_analysis/service/data_encoding.py](../src/user_behavior_analysis/service/data_encoding.py) | 压缩字段类型，同时保持规范业务值不变。 |
| [src/user_behavior_analysis/service/preprocessing.py](../src/user_behavior_analysis/service/preprocessing.py) | 编排事件类型压缩、Parquet及三维基础聚合。 |
| [src/user_behavior_analysis/service/storage_benchmark.py](../src/user_behavior_analysis/service/storage_benchmark.py) | 用业务值等价的完整工作负载比较CSV与Parquet读写。 |
| [tests/integration/test_preprocessing_pipeline.py](../tests/integration/test_preprocessing_pipeline.py) | 验证压缩事件与全维聚合的端到端结果。 |
| [tests/unit/test_aggregate_audit.py](../tests/unit/test_aggregate_audit.py) | 验证聚合数值发生平衡篡改时仍能被逐单元发现。 |
| [tests/unit/test_preprocessing.py](../tests/unit/test_preprocessing.py) | 验证无损类型转换与登记数据读取保护。 |

<a id="s2_01"></a>
## 2.1 SQLite数据库搭建与SQL基础分析

| 路径 | 用途 |
| --- | --- |
| [data/catalog/analysis_raw_v1.json](../data/catalog/analysis_raw_v1.json) | 登记规范化SQLite数据库、结构和输入指纹。 |
| [docs/sqlite_analysis.md](../docs/sqlite_analysis.md) | 说明SQLite规范化结构、索引、查询与Python接口。 |
| [outputs/reports/stage2_step1_20261024/README.md](../outputs/reports/stage2_step1_20261024/README.md) | 2.1 SQLite数据库搭建与SQL基础分析的成果导航、结果说明和证据入口。 |
| [outputs/reports/stage2_step1_20261024/database.json](../outputs/reports/stage2_step1_20261024/database.json) | SQLite建库参数、结构、数量和资源结果。 |
| [outputs/reports/stage2_step1_20261024/database_audit.json](../outputs/reports/stage2_step1_20261024/database_audit.json) | SQLite主外键及独立数量控制结果。 |
| [outputs/reports/stage2_step1_20261024/quality.json](../outputs/reports/stage2_step1_20261024/quality.json) | 当时运行的规范、测试与类型检查结果。 |
| [outputs/reports/stage2_step1_20261024/sql_analysis.json](../outputs/reports/stage2_step1_20261024/sql_analysis.json) | 11项全量SQL导出清单、查询说明和控制统计。 |
| [outputs/reports/stage2_step1_20261024/summaries/behavior_distribution.csv](../outputs/reports/stage2_step1_20261024/summaries/behavior_distribution.csv) | 统计四种行为记录数量与占比。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [outputs/reports/stage2_step1_20261024/summaries/daily_active.csv](../outputs/reports/stage2_step1_20261024/summaries/daily_active.csv) | 按日统计独立活跃用户。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [outputs/reports/stage2_step1_20261024/summaries/funnel_reach.csv](../outputs/reports/stage2_step1_20261024/summaries/funnel_reach.csv) | 统计各行为到达覆盖，不假设同小时先后。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [outputs/reports/stage2_step1_20261024/summaries/overview.csv](../outputs/reports/stage2_step1_20261024/summaries/overview.csv) | 统计有效记录、用户、商品、类目和时间覆盖。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [outputs/reports/stage2_step1_20261024/summaries/popular_categories.csv](../outputs/reports/stage2_step1_20261024/summaries/popular_categories.csv) | 按行为统计热门类目与覆盖。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [outputs/reports/stage2_step1_20261024/summaries/popular_items.csv](../outputs/reports/stage2_step1_20261024/summaries/popular_items.csv) | 按行为统计热门商品与覆盖。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [outputs/reports/stage2_step1_20261024/summaries/strict_funnel.csv](../outputs/reports/stage2_step1_20261024/summaries/strict_funnel.csv) | 计算跨小时严格顺序路径的候选及转化。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [outputs/reports/stage2_step1_20261024/summaries/user_proxy_segments.csv](../outputs/reports/stage2_step1_20261024/summaries/user_proxy_segments.csv) | 按RF与购买记录次数代理构建用户分群。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [outputs/reports/stage2_step1_20261024/summaries/weekly_active.csv](../outputs/reports/stage2_step1_20261024/summaries/weekly_active.csv) | 统计滚动周活跃用户。 此文件为可同步摘要，完整导出以sql_analysis.json为准。 |
| [scripts/run_sql_analysis.py](../scripts/run_sql_analysis.py) | 导出11项SQL的全量结果与小型摘要。 |
| [sql/diagnostics.sql](../sql/diagnostics.sql) | 检查建库后的主键、外键、数量与一致性。 |
| [sql/indexes.sql](../sql/indexes.sql) | 建立时间、用户、商品与行为查询所需索引。 |
| [sql/queries/behavior_distribution.sql](../sql/queries/behavior_distribution.sql) | 统计四种行为记录数量与占比。 |
| [sql/queries/daily_active.sql](../sql/queries/daily_active.sql) | 按日统计独立活跃用户。 |
| [sql/queries/funnel_reach.sql](../sql/queries/funnel_reach.sql) | 统计各行为到达覆盖，不假设同小时先后。 |
| [sql/queries/item_repurchase.sql](../sql/queries/item_repurchase.sql) | 统计商品跨日期再次购买记录代理。 |
| [sql/queries/overview.sql](../sql/queries/overview.sql) | 统计有效记录、用户、商品、类目和时间覆盖。 |
| [sql/queries/popular_categories.sql](../sql/queries/popular_categories.sql) | 按行为统计热门类目与覆盖。 |
| [sql/queries/popular_items.sql](../sql/queries/popular_items.sql) | 按行为统计热门商品与覆盖。 |
| [sql/queries/strict_funnel.sql](../sql/queries/strict_funnel.sql) | 计算跨小时严格顺序路径的候选及转化。 |
| [sql/queries/user_proxy_segments.sql](../sql/queries/user_proxy_segments.sql) | 按RF与购买记录次数代理构建用户分群。 |
| [sql/queries/user_sequences.sql](../sql/queries/user_sequences.sql) | 按小时整理用户行为序列，保留同小时并列。 |
| [sql/queries/weekly_active.sql](../sql/queries/weekly_active.sql) | 统计滚动周活跃用户。 |
| [sql/schema.sql](../sql/schema.sql) | 定义用户、商品、时间维表与行为事实表。 |
| [src/user_behavior_analysis/dao/database_repository.py](../src/user_behavior_analysis/dao/database_repository.py) | 创建规范化SQLite事实表/维表并执行分批参数化写入。 |
| [src/user_behavior_analysis/dao/sqlite_client.py](../src/user_behavior_analysis/dao/sqlite_client.py) | 以只读、参数化方式执行SQL并返回Pandas DataFrame。 |
| [src/user_behavior_analysis/models/database_models.py](../src/user_behavior_analysis/models/database_models.py) | 定义建库、表结构与查询验收结果的数据结构。 |
| [src/user_behavior_analysis/service/database.py](../src/user_behavior_analysis/service/database.py) | 将已登记的全部有效记录建库，并核对结构与数量。 |
| [src/user_behavior_analysis/service/sql_analysis.py](../src/user_behavior_analysis/service/sql_analysis.py) | 执行登记SQL，分批保存全量CSV和小型结果摘要。 |
| [tests/unit/test_database.py](../tests/unit/test_database.py) | 验证规范化导入安全及只读查询。 |

<a id="s2_02"></a>
## 2.2 全维度特征体系构建

| 路径 | 用途 |
| --- | --- |
| [configs/feature_system.json](../configs/feature_system.json) | 配置特征窗口、截点、SVD与共现等源特征参数。 |
| [data/catalog/features_raw_v2.json](../data/catalog/features_raw_v2.json) | 登记四截点实体、交互、序列与隐式特征文件。 |
| [data/catalog/prejoined_wide_v1.json](../data/catalog/prejoined_wide_v1.json) | 登记审计通过的四截点预拼接宽表。 |
| [docs/feature_dictionary.md](../docs/feature_dictionary.md) | 引导区分源特征定义、筛选状态和预处理表示。 |
| [docs/feature_system.md](../docs/feature_system.md) | 说明439标量、6类序列、窗口、公式和冻结历史边界。 |
| [docs/intermediate_table_design.md](../docs/intermediate_table_design.md) | 区分基础聚合、实体特征、宽表、标签和模型矩阵。 |
| [docs/prejoined_features.md](../docs/prejoined_features.md) | 定义预拼接表的三键、连接关系、字段来源及质量检查。 |
| [docs/requirements/feature_split_reference.xlsx](../docs/requirements/feature_split_reference.xlsx) | 保存特征拆分整理的参考模板，不等同于当前正式字典。 |
| [outputs/reports/feature_system_20261029/README.md](../outputs/reports/feature_system_20261029/README.md) | 2.2 全维度特征体系构建的成果导航、结果说明和证据入口。 |
| [outputs/reports/feature_system_20261029/base_rebuild.json](../outputs/reports/feature_system_20261029/base_rebuild.json) | 全部原记录基表的生成、数量和版本记录。 |
| [outputs/reports/feature_system_20261029/delivery_audit.json](../outputs/reports/feature_system_20261029/delivery_audit.json) | 源特征字典、快照与输入一致性核对。 |
| [outputs/reports/feature_system_20261029/feature_dictionary.json](../outputs/reports/feature_system_20261029/feature_dictionary.json) | 机器可读的445条源特征字典。 |
| [outputs/reports/feature_system_20261029/feature_dictionary.xlsx](../outputs/reports/feature_system_20261029/feature_dictionary.xlsx) | 以Excel展示原始445条特征定义、公式和依赖。 |
| [outputs/reports/feature_system_20261029/latent_fit.json](../outputs/reports/feature_system_20261029/latent_fit.json) | 交互SVD与共现的训练拟合范围和模型记录。 |
| [outputs/reports/feature_system_20261029/quality_profiles.json](../outputs/reports/feature_system_20261029/quality_profiles.json) | 各特征缺失、覆盖和质量画像。 |
| [outputs/reports/feature_system_20261029/run_record.json](../outputs/reports/feature_system_20261029/run_record.json) | 源特征任务的参数、资源和完成记录。 |
| [outputs/reports/feature_system_20261029/snapshot_2025-11-25.json](../outputs/reports/feature_system_20261029/snapshot_2025-11-25.json) | 2025-11-25截点的历史范围、特征数量与质量记录。 |
| [outputs/reports/feature_system_20261029/snapshot_2025-12-02.json](../outputs/reports/feature_system_20261029/snapshot_2025-12-02.json) | 2025-12-02截点的历史范围、特征数量与质量记录。 |
| [outputs/reports/feature_system_20261029/snapshot_2025-12-09.json](../outputs/reports/feature_system_20261029/snapshot_2025-12-09.json) | 2025-12-09截点的历史范围、特征数量与质量记录。 |
| [outputs/reports/feature_system_20261029/snapshot_2025-12-19.json](../outputs/reports/feature_system_20261029/snapshot_2025-12-19.json) | 2025-12-19截点的历史范围、特征数量与质量记录。 |
| [outputs/reports/feature_system_20261029/static_checks.json](../outputs/reports/feature_system_20261029/static_checks.json) | 源特征定义和表达式的静态核对。 |
| [outputs/reports/feature_system_20261029/summary.json](../outputs/reports/feature_system_20261029/summary.json) | 四截点源特征数量和总体生成结果。 |
| [outputs/reports/prejoined_wide_20261107/README.md](../outputs/reports/prejoined_wide_20261107/README.md) | 2.2 全维度特征体系构建的成果导航、结果说明和证据入口。 |
| [outputs/reports/prejoined_wide_20261107/audit.json](../outputs/reports/prejoined_wide_20261107/audit.json) | 验收结果、检查项及通过状态。 |
| [outputs/reports/prejoined_wide_20261107/field_profiles.json](../outputs/reports/prejoined_wide_20261107/field_profiles.json) | 宽表候选行的逐字段缺失及覆盖画像。 |
| [outputs/reports/prejoined_wide_20261107/quality.json](../outputs/reports/prejoined_wide_20261107/quality.json) | 当时运行的规范、测试与类型检查结果。 |
| [outputs/reports/prejoined_wide_20261107/reader_validation.json](../outputs/reports/prejoined_wide_20261107/reader_validation.json) | 受限宽表读取接口的验证结果。 |
| [outputs/reports/prejoined_wide_20261107/root_inventory.json](../outputs/reports/prejoined_wide_20261107/root_inventory.json) | 该交付时点的根目录文件核对。 |
| [outputs/reports/prejoined_wide_20261107/source_manifest.json](../outputs/reports/prejoined_wide_20261107/source_manifest.json) | 生成该版本使用的源代码及依赖文件指纹快照。 |
| [scripts/audit_feature_delivery.py](../scripts/audit_feature_delivery.py) | 核验源特征、清单、公式和时间边界。 |
| [scripts/audit_wide_features.py](../scripts/audit_wide_features.py) | 完整核对并登记已有预拼接宽表。 |
| [scripts/read_wide_features.py](../scripts/read_wide_features.py) | 按列和行数边界预览已登记宽表。 |
| [scripts/run_features.py](../scripts/run_features.py) | 执行全记录探索、基表重建与四截点源特征生成。 |
| [src/user_behavior_analysis/dao/feature_repository.py](../src/user_behavior_analysis/dao/feature_repository.py) | 管理特征输出路径、DuckDB连接和分批执行。 |
| [src/user_behavior_analysis/dao/wide_repository.py](../src/user_behavior_analysis/dao/wide_repository.py) | 按清单、列名和行数边界读取预拼接宽表，并校验指纹。 |
| [src/user_behavior_analysis/models/feature_models.py](../src/user_behavior_analysis/models/feature_models.py) | 定义全记录特征系统的路径、窗口和参数结构。 |
| [src/user_behavior_analysis/service/feature_assembly.py](../src/user_behavior_analysis/service/feature_assembly.py) | 拼接实体特征组件，输出候选用户商品关系。 |
| [src/user_behavior_analysis/service/feature_base.py](../src/user_behavior_analysis/service/feature_base.py) | 按全部有效原记录重建base_raw_v2事件与基础聚合。 |
| [src/user_behavior_analysis/service/feature_business.py](../src/user_behavior_analysis/service/feature_business.py) | 计算生命周期、RF代理、偏好强度与类目竞争度。 |
| [src/user_behavior_analysis/service/feature_explanations.py](../src/user_behavior_analysis/service/feature_explanations.py) | 解释已保存的公式、转换字段与源定义。 |
| [src/user_behavior_analysis/service/feature_funnels.py](../src/user_behavior_analysis/service/feature_funnels.py) | 以跨小时严格顺序计算历史路径与漏斗特征。 |
| [src/user_behavior_analysis/service/feature_latent_fit.py](../src/user_behavior_analysis/service/feature_latent_fit.py) | 只用训练历史拟合交互SVD和商品共现邻域。 |
| [src/user_behavior_analysis/service/feature_latent_transform.py](../src/user_behavior_analysis/service/feature_latent_transform.py) | 用冻结隐式模型投影后续历史并生成组合特征。 |
| [src/user_behavior_analysis/service/feature_pipeline.py](../src/user_behavior_analysis/service/feature_pipeline.py) | 按截点编排全记录特征，支持完成记录与断点续跑。 |
| [src/user_behavior_analysis/service/feature_quality.py](../src/user_behavior_analysis/service/feature_quality.py) | 分析真实缺失、覆盖及特征时间和数量不变量。 |
| [src/user_behavior_analysis/service/feature_registry.py](../src/user_behavior_analysis/service/feature_registry.py) | 从同一注册表生成特征表达式与对应字典条目。 |
| [src/user_behavior_analysis/service/feature_reporting.py](../src/user_behavior_analysis/service/feature_reporting.py) | 输出源特征定义、数量、数据依赖与质量结果。 |
| [src/user_behavior_analysis/service/feature_sequences.py](../src/user_behavior_analysis/service/feature_sequences.py) | 构建小时序列统计及有界序列数组，保留同小时并列语义。 |
| [src/user_behavior_analysis/service/feature_snapshots.py](../src/user_behavior_analysis/service/feature_snapshots.py) | 按历史截点生成用户、商品、类目及交互快照。 |
| [src/user_behavior_analysis/service/wide_audit.py](../src/user_behavior_analysis/service/wide_audit.py) | 完整核验四截点预拼接表，通过后才登记数据入口。 |
| [src/user_behavior_analysis/service/wide_contracts.py](../src/user_behavior_analysis/service/wide_contracts.py) | 检查三键唯一、字段匹配及439标量源值连接。 |
| [src/user_behavior_analysis/service/wide_profiles.py](../src/user_behavior_analysis/service/wide_profiles.py) | 在候选行粒度统计宽表缺失与有效覆盖。 |
| [tests/integration/test_feature_boundaries.py](../tests/integration/test_feature_boundaries.py) | 验证历史特征、未来标签和序列的时间边界。 |
| [tests/unit/test_feature_contracts.py](../tests/unit/test_feature_contracts.py) | 验证特征定义与稀疏交互边界。 |
| [tests/unit/test_wide_contracts.py](../tests/unit/test_wide_contracts.py) | 验证主键、列缺失和错误连接的拒绝条件。 |
| [tests/unit/test_wide_reader.py](../tests/unit/test_wide_reader.py) | 验证宽表列/行边界与清单验证。 |

<a id="s2_03"></a>
## 2.3 特征预处理与有效性验证

| 路径 | 用途 |
| --- | --- |
| [configs/feature_validation.json](../configs/feature_validation.json) | 配置标签窗口、划分、筛选和分组LR实验。 |
| [configs/stage2_delivery.json](../configs/stage2_delivery.json) | 配置目标编码、预嵌入、冻结矩阵和交付输出。 |
| [data/catalog/feature_validation_v1.json](../data/catalog/feature_validation_v1.json) | 登记对级标签、模型样本与第一轮筛选实验。 |
| [data/catalog/stage2_complete_v1.json](../data/catalog/stage2_complete_v1.json) | 登记冻结的259列特征矩阵、变换和交付版本。 |
| [docs/feature_validation.md](../docs/feature_validation.md) | 定义对级标签、时间划分、分组筛选与LR消融方法。 |
| [docs/stage2_preprocessing.md](../docs/stage2_preprocessing.md) | 说明目标编码、缩放、稀疏投影与259列矩阵边界。 |
| [outputs/reports/feature_validation_20261114/README.md](../outputs/reports/feature_validation_20261114/README.md) | 2.3 特征预处理与有效性验证的成果导航、结果说明和证据入口。 |
| [outputs/reports/feature_validation_20261114/audit.json](../outputs/reports/feature_validation_20261114/audit.json) | 验收结果、检查项及通过状态。 |
| [outputs/reports/feature_validation_20261114/experiments.json](../outputs/reports/feature_validation_20261114/experiments.json) | 第一轮六组固定LR模型、分群效果与完整评价。 |
| [outputs/reports/feature_validation_20261114/feature_decisions.csv](../outputs/reports/feature_validation_20261114/feature_decisions.csv) | 逐标量保留、排除、暂缓及业务保护的原因。 |
| [outputs/reports/feature_validation_20261114/figures/ablation_metrics.png](../outputs/reports/feature_validation_20261114/figures/ablation_metrics.png) | 分组LR验证及测试指标对比，可直接查看或插入报告。 |
| [outputs/reports/feature_validation_20261114/figures/ablation_metrics.svg](../outputs/reports/feature_validation_20261114/figures/ablation_metrics.svg) | 分组LR验证及测试指标对比，适合无损放大与导出。 |
| [outputs/reports/feature_validation_20261114/figures/labels_and_candidate_coverage.png](../outputs/reports/feature_validation_20261114/figures/labels_and_candidate_coverage.png) | 四截点标签与候选购买覆盖，可直接查看或插入报告。 |
| [outputs/reports/feature_validation_20261114/figures/labels_and_candidate_coverage.svg](../outputs/reports/feature_validation_20261114/figures/labels_and_candidate_coverage.svg) | 四截点标签与候选购买覆盖，适合无损放大与导出。 |
| [outputs/reports/feature_validation_20261114/frozen_validation_choice.json](../outputs/reports/feature_validation_20261114/frozen_validation_choice.json) | 测试前冻结的第一轮验证集选择。 |
| [outputs/reports/feature_validation_20261114/immutable_delivery_guard.json](../outputs/reports/feature_validation_20261114/immutable_delivery_guard.json) | 已冻结样本和前序产物未被修改的核对记录。 |
| [outputs/reports/feature_validation_20261114/metrics.csv](../outputs/reports/feature_validation_20261114/metrics.csv) | 第一轮LR的可筛选指标明细。 |
| [outputs/reports/feature_validation_20261114/prediction_replay.json](../outputs/reports/feature_validation_20261114/prediction_replay.json) | 保存模型直接重算概率的一致性结果。 |
| [outputs/reports/feature_validation_20261114/quality.json](../outputs/reports/feature_validation_20261114/quality.json) | 当时运行的规范、测试与类型检查结果。 |
| [outputs/reports/feature_validation_20261114/run_state.json](../outputs/reports/feature_validation_20261114/run_state.json) | 任务步骤、资源、参数与完成状态。 |
| [outputs/reports/feature_validation_20261114/samples.json](../outputs/reports/feature_validation_20261114/samples.json) | 四截点候选、正负例、未成熟标签及候选召回控制。 |
| [outputs/reports/feature_validation_20261114/selection.json](../outputs/reports/feature_validation_20261114/selection.json) | 训练期画像、筛选阈值、分组及保留清单。 |
| [outputs/reports/feature_validation_20261114/source_manifest.json](../outputs/reports/feature_validation_20261114/source_manifest.json) | 生成该版本使用的源代码及依赖文件指纹快照。 |
| [outputs/reports/feature_validation_20261114/training_group_diagnostics.json](../outputs/reports/feature_validation_20261114/training_group_diagnostics.json) | 完整训练用户群及低覆盖特征的支持与诊断。 |
| [outputs/reports/stage2/encoding_experiments.json](../outputs/reports/stage2/encoding_experiments.json) | 目标编码/预嵌入六个新模型与两个冻结参考的对照。 |
| [outputs/reports/stage2/encoding_metrics.csv](../outputs/reports/stage2/encoding_metrics.csv) | 编码对照的分模型、分群和覆盖指标明细。 |
| [outputs/reports/stage2/encoding_validation_choice.json](../outputs/reports/stage2/encoding_validation_choice.json) | 测试前冻结的编码对照验证集选择。 |
| [outputs/reports/stage2/feature_dictionary.html](../outputs/reports/stage2/feature_dictionary.html) | 可检索的源定义、筛选、预处理与矩阵映射字典。 |
| [outputs/reports/stage2/feature_dictionary.json](../outputs/reports/stage2/feature_dictionary.json) | 机器可读的源定义、筛选、预处理与矩阵映射字典。 |
| [outputs/reports/stage2/feature_dictionary.xlsx](../outputs/reports/stage2/feature_dictionary.xlsx) | 五张工作表覆盖 445 项定义、16 个正式模型输入、预处理、矩阵和实验对照。 |
| [outputs/reports/stage2/figures/correlation_basic.csv](../outputs/reports/stage2/figures/correlation_basic.csv) | 基础统计组内数值Spearman相关性数值明细。 |
| [outputs/reports/stage2/figures/correlation_basic.png](../outputs/reports/stage2/figures/correlation_basic.png) | 基础统计组内数值Spearman相关性位图。 |
| [outputs/reports/stage2/figures/correlation_basic.svg](../outputs/reports/stage2/figures/correlation_basic.svg) | 基础统计组内数值Spearman相关性矢量图。 |
| [outputs/reports/stage2/figures/correlation_business.csv](../outputs/reports/stage2/figures/correlation_business.csv) | 业务转化组内数值Spearman相关性数值明细。 |
| [outputs/reports/stage2/figures/correlation_business.png](../outputs/reports/stage2/figures/correlation_business.png) | 业务转化组内数值Spearman相关性位图。 |
| [outputs/reports/stage2/figures/correlation_business.svg](../outputs/reports/stage2/figures/correlation_business.svg) | 业务转化组内数值Spearman相关性矢量图。 |
| [outputs/reports/stage2/figures/correlation_cooccurrence.csv](../outputs/reports/stage2/figures/correlation_cooccurrence.csv) | 共现组内数值Spearman相关性数值明细。 |
| [outputs/reports/stage2/figures/correlation_cooccurrence.png](../outputs/reports/stage2/figures/correlation_cooccurrence.png) | 共现组内数值Spearman相关性位图。 |
| [outputs/reports/stage2/figures/correlation_cooccurrence.svg](../outputs/reports/stage2/figures/correlation_cooccurrence.svg) | 共现组内数值Spearman相关性矢量图。 |
| [outputs/reports/stage2/figures/correlation_sequence.csv](../outputs/reports/stage2/figures/correlation_sequence.csv) | 序列统计组内数值Spearman相关性数值明细。 |
| [outputs/reports/stage2/figures/correlation_sequence.png](../outputs/reports/stage2/figures/correlation_sequence.png) | 序列统计组内数值Spearman相关性位图。 |
| [outputs/reports/stage2/figures/correlation_sequence.svg](../outputs/reports/stage2/figures/correlation_sequence.svg) | 序列统计组内数值Spearman相关性矢量图。 |
| [outputs/reports/stage2/figures/correlation_svd.csv](../outputs/reports/stage2/figures/correlation_svd.csv) | 交互SVD组内数值Spearman相关性数值明细。 |
| [outputs/reports/stage2/figures/correlation_svd.png](../outputs/reports/stage2/figures/correlation_svd.png) | 交互SVD组内数值Spearman相关性位图。 |
| [outputs/reports/stage2/figures/correlation_svd.svg](../outputs/reports/stage2/figures/correlation_svd.svg) | 交互SVD组内数值Spearman相关性矢量图。 |
| [outputs/reports/stage2/figures/mi_basic.png](../outputs/reports/stage2/figures/mi_basic.png) | 基础统计组内训练互信息排名位图。 |
| [outputs/reports/stage2/figures/mi_basic.svg](../outputs/reports/stage2/figures/mi_basic.svg) | 基础统计组内训练互信息排名矢量图。 |
| [outputs/reports/stage2/figures/mi_business.png](../outputs/reports/stage2/figures/mi_business.png) | 业务转化组内训练互信息排名位图。 |
| [outputs/reports/stage2/figures/mi_business.svg](../outputs/reports/stage2/figures/mi_business.svg) | 业务转化组内训练互信息排名矢量图。 |
| [outputs/reports/stage2/figures/mi_cooccurrence.png](../outputs/reports/stage2/figures/mi_cooccurrence.png) | 共现组内训练互信息排名位图。 |
| [outputs/reports/stage2/figures/mi_cooccurrence.svg](../outputs/reports/stage2/figures/mi_cooccurrence.svg) | 共现组内训练互信息排名矢量图。 |
| [outputs/reports/stage2/figures/mi_sequence.png](../outputs/reports/stage2/figures/mi_sequence.png) | 序列统计组内训练互信息排名位图。 |
| [outputs/reports/stage2/figures/mi_sequence.svg](../outputs/reports/stage2/figures/mi_sequence.svg) | 序列统计组内训练互信息排名矢量图。 |
| [outputs/reports/stage2/figures/mi_svd.png](../outputs/reports/stage2/figures/mi_svd.png) | 交互SVD组内训练互信息排名位图。 |
| [outputs/reports/stage2/figures/mi_svd.svg](../outputs/reports/stage2/figures/mi_svd.svg) | 交互SVD组内训练互信息排名矢量图。 |
| [outputs/reports/stage2/importance_rank.csv](../outputs/reports/stage2/importance_rank.csv) | 训练期按特征组排列的互信息和状态。 |
| [outputs/reports/stage2/preprocessing.json](../outputs/reports/stage2/preprocessing.json) | 已拟合转换、输出文件和完整数据指纹。 |
| [outputs/reports/stage2/selected_correlations.csv](../outputs/reports/stage2/selected_correlations.csv) | 所选数值特征的完整Spearman相关性。 |
| [outputs/reports/stage2_stability_v1/README.md](../outputs/reports/stage2_stability_v1/README.md) | 解释冻结特征随时间和用户组的覆盖与关联变化。 |
| [outputs/reports/stage2_stability_v1/audit.json](../outputs/reports/stage2_stability_v1/audit.json) | 核对跨截点样本量、训练分箱、输入及支持不足统计。 |
| [outputs/reports/stage2_stability_v1/feature_stability.csv](../outputs/reports/stage2_stability_v1/feature_stability.csv) | 按成熟截点、用户层和冻结字段记录覆盖、分布、Pearson 与互信息。 |
| [scripts/audit_feature_stability.py](../scripts/audit_feature_stability.py) | 流式复核成熟截点的冻结特征覆盖、Pearson 和互信息。 |
| [scripts/export_feature_dictionary.py](../scripts/export_feature_dictionary.py) | 从特征与实验 JSON 导出可筛选的正式 Excel 字典。 |
| [scripts/run_feature_validation.py](../scripts/run_feature_validation.py) | 构建对级样本并运行训练期筛选、分组LR与诊断。 |
| [scripts/run_stage2_completion.py](../scripts/run_stage2_completion.py) | 执行目标编码、预嵌入、矩阵、固定对照及交付报告。 |
| [src/user_behavior_analysis/dao/completion_repository.py](../src/user_behavior_analysis/dao/completion_repository.py) | 读取第二阶段交付配置，定位已验收样本与新版本输出。 |
| [src/user_behavior_analysis/dao/validation_repository.py](../src/user_behavior_analysis/dao/validation_repository.py) | 加载监督验证配置，分片读取冻结样本。 |
| [src/user_behavior_analysis/models/encoding_models.py](../src/user_behavior_analysis/models/encoding_models.py) | 保存目标编码、交叉拟合和冻结稀疏投影的状态结构。 |
| [src/user_behavior_analysis/models/validation_models.py](../src/user_behavior_analysis/models/validation_models.py) | 定义训练期筛选、预处理状态与实验路径结构。 |
| [src/user_behavior_analysis/service/completion_audit.py](../src/user_behavior_analysis/service/completion_audit.py) | 逐行重放最终矩阵及保存模型的预测概率。 |
| [src/user_behavior_analysis/service/completion_experiments.py](../src/user_behavior_analysis/service/completion_experiments.py) | 对比冻结OHE参考、目标编码和稀疏预嵌入的分组LR实验。 |
| [src/user_behavior_analysis/service/completion_pipeline.py](../src/user_behavior_analysis/service/completion_pipeline.py) | 只用训练期拟合变换，生成四截点矩阵与三键侧表。 |
| [src/user_behavior_analysis/service/pair_targets.py](../src/user_behavior_analysis/service/pair_targets.py) | 构建候选用户商品对未来7天稠密标签并独立核对原事件。 |
| [src/user_behavior_analysis/service/sample_pipeline.py](../src/user_behavior_analysis/service/sample_pipeline.py) | 独立保存对级标签，按截点/用户/商品连接宽表与模型样本。 |
| [src/user_behavior_analysis/service/sparse_embedding.py](../src/user_behavior_analysis/service/sparse_embedding.py) | 把训练类别稀疏输入投影成冻结的8维表示。 |
| [src/user_behavior_analysis/service/stage2_dictionary.py](../src/user_behavior_analysis/service/stage2_dictionary.py) | 关联源定义、实际筛选决策与新增预处理表示。 |
| [src/user_behavior_analysis/service/target_encoding.py](../src/user_behavior_analysis/service/target_encoding.py) | 按训练用户交叉拟合类目购买率，冻结映射和未知回退。 |
| [src/user_behavior_analysis/service/validation_diagnostics.py](../src/user_behavior_analysis/service/validation_diagnostics.py) | 审计冻结筛选，核对完整训练人群及稀有覆盖支持量。 |
| [src/user_behavior_analysis/service/validation_experiments.py](../src/user_behavior_analysis/service/validation_experiments.py) | 以相同冻结样本运行预先声明的分组LR增量实验。 |
| [src/user_behavior_analysis/service/validation_groups.py](../src/user_behavior_analysis/service/validation_groups.py) | 为标量指定唯一实验组，并按历史定义用户群。 |
| [src/user_behavior_analysis/service/validation_metrics.py](../src/user_behavior_analysis/service/validation_metrics.py) | 计算分类指标、类支持量及用户聚类不确定性。 |
| [src/user_behavior_analysis/service/validation_preprocessing.py](../src/user_behavior_analysis/service/validation_preprocessing.py) | 执行训练拟合的填充、稀疏类别编码和数值缩放。 |
| [src/user_behavior_analysis/service/validation_reporting.py](../src/user_behavior_analysis/service/validation_reporting.py) | 根据保存证据生成对级标签、筛选和LR验收报告。 |
| [src/user_behavior_analysis/service/validation_selection.py](../src/user_behavior_analysis/service/validation_selection.py) | 仅用训练样本进行画像、方差、相关性与互信息筛选。 |
| [tests/unit/test_feature_export.py](../tests/unit/test_feature_export.py) | 检查特征模板、筛选结果与正式输入的逐列映射。 |
| [tests/unit/test_pair_targets.py](../tests/unit/test_pair_targets.py) | 验证同商品未来标签、成熟窗口与三键连接。 |
| [tests/unit/test_target_encoding.py](../tests/unit/test_target_encoding.py) | 验证用户折外编码、未知回退与冻结稀疏投影。 |
| [tests/unit/test_validation_contracts.py](../tests/unit/test_validation_contracts.py) | 验证时间边界、穷尽分组与业务保护。 |
| [tests/unit/test_validation_preprocessing.py](../tests/unit/test_validation_preprocessing.py) | 验证冻结变换、组核算及评价指标。 |

<a id="s2_04"></a>
## 2.4 多维度探索性数据分析

| 路径 | 用途 |
| --- | --- |
| [configs/eda_dashboard1.json](../configs/eda_dashboard1.json) | 配置探索窗口、分箱和看板数据入口。 |
| [data/catalog/eda_dashboard1_20261029.json](../data/catalog/eda_dashboard1_20261029.json) | 登记基础EDA生成器使用的数据与结果版本。 |
| [data/summaries/eda_support_v1/category_purchase_cycles.csv](../data/summaries/eda_support_v1/category_purchase_cycles.csv) | 类目首次观察至购买的小时级周期统计。 |
| [data/summaries/eda_support_v1/category_repeat_proxies.csv](../data/summaries/eda_support_v1/category_repeat_proxies.csv) | 类目跨日期购买记录的复购代理统计。 |
| [data/summaries/eda_support_v1/feature_evidence.json](../data/summaries/eda_support_v1/feature_evidence.json) | 特征构建前后的补充EDA证据摘要。 |
| [data/summaries/eda_support_v1/latent_coverage.csv](../data/summaries/eda_support_v1/latent_coverage.csv) | 按截点、人群及高级特征组统计有效覆盖。 |
| [data/summaries/eda_support_v1/manifest.json](../data/summaries/eda_support_v1/manifest.json) | 该补充统计集各文件的版本、来源及指纹。 |
| [data/summaries/eda_support_v1/rf_proxy_segments.csv](../data/summaries/eda_support_v1/rf_proxy_segments.csv) | 四类RF代理用户的行为与购买覆盖统计。 |
| [data/summaries/eda_support_v1/standardized_associations.csv](../data/summaries/eda_support_v1/standardized_associations.csv) | 按活跃与既往购买分层的描述性未来关联。 |
| [docs/dashboard_acceptance.md](../docs/dashboard_acceptance.md) | 逐一核对两张看板的九个模块、筛选范围和代理指标。 |
| [docs/eda_dashboard1.md](../docs/eda_dashboard1.md) | 解释看板启动、全局筛选、指标分母、下钻和分析边界。 |
| [docs/requirements/dashboard_outline.pdf](../docs/requirements/dashboard_outline.pdf) | 保存看板模块、指标与展示的原始设计参考。 |
| [outputs/reports/dashboard_publication_20261117/hourly.json](../outputs/reports/dashboard_publication_20261117/hourly.json) | 17 组首次浏览小时与未来购买对照。 |
| [outputs/reports/dashboard_publication_20261117/manifest.json](../outputs/reports/dashboard_publication_20261117/manifest.json) | 列出17个在线视图的筛选、内容指纹、记录数及完整数据来源。 |
| [outputs/reports/dashboard_publication_20261117/publication_audit.json](../outputs/reports/dashboard_publication_20261117/publication_audit.json) | 以未聚合事件独立核对17视图×10指标，保存零差异、原数据指纹和CSV下载核对。 |
| [outputs/reports/dashboard_publication_20261117/view_01.json](../outputs/reports/dashboard_publication_20261117/view_01.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群low_activity，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_02.json](../outputs/reports/dashboard_publication_20261117/view_02.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群high_activity，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_03.json](../outputs/reports/dashboard_publication_20261117/view_03.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群new_observed，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_04.json](../outputs/reports/dashboard_publication_20261117/view_04.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群high_value_proxy，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_05.json](../outputs/reports/dashboard_publication_20261117/view_05.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群potential_proxy，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_06.json](../outputs/reports/dashboard_publication_20261117/view_06.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群at_risk_proxy，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_07.json](../outputs/reports/dashboard_publication_20261117/view_07.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群dormant_proxy，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_08.json](../outputs/reports/dashboard_publication_20261117/view_08.json) | 完整数据预计算视图：2025-11-18至2025-11-24，用户群all，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_09.json](../outputs/reports/dashboard_publication_20261117/view_09.json) | 完整数据预计算视图：2025-11-25至2025-12-01，用户群all，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_10.json](../outputs/reports/dashboard_publication_20261117/view_10.json) | 完整数据预计算视图：2025-12-02至2025-12-08，用户群all，类目全部。 |
| [outputs/reports/dashboard_publication_20261117/view_11.json](../outputs/reports/dashboard_publication_20261117/view_11.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群all，类目1863。 |
| [outputs/reports/dashboard_publication_20261117/view_12.json](../outputs/reports/dashboard_publication_20261117/view_12.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群all，类目13230。 |
| [outputs/reports/dashboard_publication_20261117/view_13.json](../outputs/reports/dashboard_publication_20261117/view_13.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群all，类目5027。 |
| [outputs/reports/dashboard_publication_20261117/view_14.json](../outputs/reports/dashboard_publication_20261117/view_14.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群all，类目5894。 |
| [outputs/reports/dashboard_publication_20261117/view_15.json](../outputs/reports/dashboard_publication_20261117/view_15.json) | 完整数据预计算视图：2025-11-18至2025-12-18，用户群all，类目6513。 |
| [outputs/reports/stage2/eda_audit.json](../outputs/reports/stage2/eda_audit.json) | 对全局组合筛选与未聚合原事件的独立控制。 |
| [outputs/reports/stage2/eda_baseline.json](../outputs/reports/stage2/eda_baseline.json) | 全窗口默认筛选下的EDA聚合结果。 |
| [outputs/reports/stage2/eda_mature_example.json](../outputs/reports/stage2/eda_mature_example.json) | 成熟截点的对级和用户级未来购买示例。 |
| [outputs/reports/stage2/figures/eda_activity.png](../outputs/reports/stage2/figures/eda_activity.png) | 用户活跃程度长尾分布，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_activity.svg](../outputs/reports/stage2/figures/eda_activity.svg) | 用户活跃程度长尾分布，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_behavior.png](../outputs/reports/stage2/figures/eda_behavior.png) | 四行为分布，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_behavior.svg](../outputs/reports/stage2/figures/eda_behavior.svg) | 四行为分布，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_categories.png](../outputs/reports/stage2/figures/eda_categories.png) | 热门类目对比，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_categories.svg](../outputs/reports/stage2/figures/eda_categories.svg) | 热门类目对比，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_category_tail.png](../outputs/reports/stage2/figures/eda_category_tail.png) | 类目长尾分布，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_category_tail.svg](../outputs/reports/stage2/figures/eda_category_tail.svg) | 类目长尾分布，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_daily.png](../outputs/reports/stage2/figures/eda_daily.png) | 日活与行为日趋势，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_daily.svg](../outputs/reports/stage2/figures/eda_daily.svg) | 日活与行为日趋势，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_hour_heatmap.png](../outputs/reports/stage2/figures/eda_hour_heatmap.png) | 每日小时活跃热力图，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_hour_heatmap.svg](../outputs/reports/stage2/figures/eda_hour_heatmap.svg) | 每日小时活跃热力图，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_hour_transitions.png](../outputs/reports/stage2/figures/eda_hour_transitions.png) | 小时多标签行为转移，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_hour_transitions.svg](../outputs/reports/stage2/figures/eda_hour_transitions.svg) | 小时多标签行为转移，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_item_quadrants.png](../outputs/reports/stage2/figures/eda_item_quadrants.png) | 商品浏览与购买覆盖象限，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_item_quadrants.svg](../outputs/reports/stage2/figures/eda_item_quadrants.svg) | 商品浏览与购买覆盖象限，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_mature_funnel.png](../outputs/reports/stage2/figures/eda_mature_funnel.png) | 成熟跨小时漏斗，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_mature_funnel.svg](../outputs/reports/stage2/figures/eda_mature_funnel.svg) | 成熟跨小时漏斗，适合无损放大与导出。 |
| [outputs/reports/stage2/figures/eda_purchase_distribution.png](../outputs/reports/stage2/figures/eda_purchase_distribution.png) | 用户购买记录次数分布，可直接查看或插入报告。 |
| [outputs/reports/stage2/figures/eda_purchase_distribution.svg](../outputs/reports/stage2/figures/eda_purchase_distribution.svg) | 用户购买记录次数分布，适合无损放大与导出。 |
| [outputs/reports/stage2/supplementary_eda.json](../outputs/reports/stage2/supplementary_eda.json) | RF、周期、复购、分群与隐式覆盖补充结果。 |
| [outputs/reports/stage2/tables/category_purchase_cycles.csv](../outputs/reports/stage2/tables/category_purchase_cycles.csv) | 类目首次观察至购买的小时级周期统计。 |
| [outputs/reports/stage2/tables/category_repeat_proxies.csv](../outputs/reports/stage2/tables/category_repeat_proxies.csv) | 类目跨日期购买记录的复购代理统计。 |
| [outputs/reports/stage2/tables/latent_coverage.csv](../outputs/reports/stage2/tables/latent_coverage.csv) | 按截点、人群及高级特征组统计有效覆盖。 |
| [outputs/reports/stage2/tables/rf_proxy_segments.csv](../outputs/reports/stage2/tables/rf_proxy_segments.csv) | 四类RF代理用户的行为与购买覆盖统计。 |
| [outputs/reports/stage2/tables/standardized_associations.csv](../outputs/reports/stage2/tables/standardized_associations.csv) | 按活跃与既往购买分层的描述性未来关联。 |
| [scripts/build_dashboard_site.py](../scripts/build_dashboard_site.py) | 核对公开聚合并构建可独立访问的两张 GitHub Pages 看板。 |
| [scripts/export_dashboard.py](../scripts/export_dashboard.py) | 从完整事件统计导出17个在线视图，复用已有基准报告并冻结源指纹。 |
| [scripts/rebuild_hourly.py](../scripts/rebuild_hourly.py) | 复算小时转化率并核对各筛选的成熟分母。 |
| [scripts/run_eda.py](../scripts/run_eda.py) | 运行基础静态EDA，输出图表和报告。 |
| [scripts/run_eda_dashboard.sh](../scripts/run_eda_dashboard.sh) | 启动本机全局联动EDA服务。 |
| [scripts/serve_eda.py](../scripts/serve_eda.py) | 解析服务参数，启动看板HTTP应用。 |
| [sql/eda/branch_funnels.sql](../sql/eda/branch_funnels.sql) | 计算允许多路径的成熟严格漏斗。 |
| [sql/eda/build_cache.sql](../sql/eda/build_cache.sql) | 为全局看板建立可重复使用的查询缓存。 |
| [sql/eda/forward_user_cohort.sql](../sql/eda/forward_user_cohort.sql) | 按历史人群统计未来用户级购买关联。 |
| [src/user_behavior_analysis/api/dashboard_server.py](../src/user_behavior_analysis/api/dashboard_server.py) | 提供本机EDA网页、筛选查询与CSV下载接口。 |
| [src/user_behavior_analysis/assets/eda/archive.js](../src/user_behavior_analysis/assets/eda/archive.js) | 适配GitHub Pages，载入预计算视图、明确筛选边界并在浏览器导出CSV。 |
| [src/user_behavior_analysis/assets/eda/dashboard.css](../src/user_behavior_analysis/assets/eda/dashboard.css) | 设置EDA页面、控件和图表的视觉样式。 |
| [src/user_behavior_analysis/assets/eda/dashboard.html](../src/user_behavior_analysis/assets/eda/dashboard.html) | 提供EDA页面布局、筛选控件和图表容器。 |
| [src/user_behavior_analysis/assets/eda/dashboard.js](../src/user_behavior_analysis/assets/eda/dashboard.js) | 调用筛选接口，更新图表、商品下钻与CSV导出。 |
| [src/user_behavior_analysis/dao/dashboard_repository.py](../src/user_behavior_analysis/dao/dashboard_repository.py) | 封装看板聚合查询结果的类型和JSON序列化。 |
| [src/user_behavior_analysis/dao/eda_repository.py](../src/user_behavior_analysis/dao/eda_repository.py) | 从保留原始记录的SQLite提取可复现EDA汇总。 |
| [src/user_behavior_analysis/models/dashboard_models.py](../src/user_behavior_analysis/models/dashboard_models.py) | 定义日期、人群、类目及商品下钻筛选条件。 |
| [src/user_behavior_analysis/models/eda_models.py](../src/user_behavior_analysis/models/eda_models.py) | 定义EDA配置和结果层共用的数据结构。 |
| [src/user_behavior_analysis/service/dashboard_publication.py](../src/user_behavior_analysis/service/dashboard_publication.py) | 核对公开聚合并构建可独立访问的两张 GitHub Pages 看板。 |
| [src/user_behavior_analysis/service/eda_analysis.py](../src/user_behavior_analysis/service/eda_analysis.py) | 计算基础行为、时段、日趋势等探索指标并明确分母。 |
| [src/user_behavior_analysis/service/eda_charts.py](../src/user_behavior_analysis/service/eda_charts.py) | 把基础EDA结果绘制成可导出的独立图表。 |
| [src/user_behavior_analysis/service/eda_entities.py](../src/user_behavior_analysis/service/eda_entities.py) | 比较商品、类目、用户群与重复计数敏感性。 |
| [src/user_behavior_analysis/service/eda_entity_charts.py](../src/user_behavior_analysis/service/eda_entity_charts.py) | 绘制实体排名、偏好、计数敏感性与人群对比图。 |
| [src/user_behavior_analysis/service/eda_reporting.py](../src/user_behavior_analysis/service/eda_reporting.py) | 把保存的探索结果组装成静态看板和说明。 |
| [src/user_behavior_analysis/service/eda_statistics.py](../src/user_behavior_analysis/service/eda_statistics.py) | 提供EDA固定分箱、描述性区间和统计工具。 |
| [src/user_behavior_analysis/service/feature_eda.py](../src/user_behavior_analysis/service/feature_eda.py) | 在特征中间表设计前提供全记录探索证据。 |
| [src/user_behavior_analysis/service/feature_eda_evidence.py](../src/user_behavior_analysis/service/feature_eda_evidence.py) | 计算RF分群、转化周期、复购代理及隐式特征覆盖等补充探索。 |
| [src/user_behavior_analysis/service/feature_eda_reporting.py](../src/user_behavior_analysis/service/feature_eda_reporting.py) | 输出补充探索表和特征证据说明。 |
| [src/user_behavior_analysis/service/interactive_eda.py](../src/user_behavior_analysis/service/interactive_eda.py) | 按日期×人群×类目重算全部核心看板指标。 |
| [src/user_behavior_analysis/service/interactive_forward.py](../src/user_behavior_analysis/service/interactive_forward.py) | 分别统计已成熟的用户级与用户商品级未来购买关联。 |
| [src/user_behavior_analysis/service/interactive_paths.py](../src/user_behavior_analysis/service/interactive_paths.py) | 重算成熟严格路径和小时多标签转移。 |
| [src/user_behavior_analysis/service/stage2_figures.py](../src/user_behavior_analysis/service/stage2_figures.py) | 导出核心EDA、组内互信息及相关性静态图。 |
| [tests/integration/test_dashboard_server.py](../tests/integration/test_dashboard_server.py) | 验证真实HTTP筛选、资源白名单和导出。 |
| [tests/unit/test_dashboard_publication.py](../tests/unit/test_dashboard_publication.py) | 验证无本地数据构建、指纹/筛选/合计拒绝、路径约束及旧发布内容排除。 |
| [tests/unit/test_eda_statistics.py](../tests/unit/test_eda_statistics.py) | 验证探索指标分母和分箱边界。 |
| [tests/unit/test_interactive_eda.py](../tests/unit/test_interactive_eda.py) | 验证日期、人群、类目联合筛选结果。 |

<a id="acceptance"></a>
## 前三阶段综合验收与结果导航

| 路径 | 用途 |
| --- | --- |
| [docs/stage1_review.md](../docs/stage1_review.md) | 引导读取第一阶段四部分的冻结验收证据。 |
| [outputs/reports/README.md](../outputs/reports/README.md) | 第一、二阶段综合验收与结果导航的成果导航、结果说明和证据入口。 |
| [outputs/reports/stage1/audit.json](../outputs/reports/stage1/audit.json) | 验收结果、检查项及通过状态。 |
| [outputs/reports/stage1/environment/environment_check.json](../outputs/reports/stage1/environment/environment_check.json) | 环境版本、资源和实际运行检查结果。 |
| [outputs/reports/stage1/quality.json](../outputs/reports/stage1/quality.json) | 当时运行的规范、测试与类型检查结果。 |
| [outputs/reports/stage2/README.md](../outputs/reports/stage2/README.md) | 第一、二阶段综合验收与结果导航的成果导航、结果说明和证据入口。 |
| [outputs/reports/stage2/audit.json](../outputs/reports/stage2/audit.json) | 验收结果、检查项及通过状态。 |
| [outputs/reports/stage2/dependency_audit.json](../outputs/reports/stage2/dependency_audit.json) | 当前交付输入依赖及冻结指纹的一致性核对。 |
| [outputs/reports/stage2/independent_data_audit.json](../outputs/reports/stage2/independent_data_audit.json) | SQLite完整性、用户小时及四截点独立数据控制。 |
| [outputs/reports/stage2/quality.json](../outputs/reports/stage2/quality.json) | 当时运行的规范、测试与类型检查结果。 |
| [outputs/reports/stage2/requirements_matrix.md](../outputs/reports/stage2/requirements_matrix.md) | 按第二阶段四部分登记技术验收点、实现、证据和未完成细项。 |
| [outputs/reports/stage2/run_state.json](../outputs/reports/stage2/run_state.json) | 任务步骤、资源、参数与完成状态。 |
| [outputs/reports/stage2/source_manifest.json](../outputs/reports/stage2/source_manifest.json) | 生成该版本使用的源代码及依赖文件指纹快照。 |
| [scripts/audit_current_data.py](../scripts/audit_current_data.py) | 独立核对当前全部原记录基表、SQLite与快照数据。 |
| [scripts/audit_stage1.py](../scripts/audit_stage1.py) | 重新执行第一阶段四部分的完整验收。 |
| [src/user_behavior_analysis/service/stage2_reporting.py](../src/user_behavior_analysis/service/stage2_reporting.py) | 汇总第二阶段数值成果、实验、说明与交付导航。 |

<a id="s3_01"></a>
## 3.1 样本构建与数据集划分

| 路径 | 用途 |
| --- | --- |
| [configs/stage3_sampling.json](../configs/stage3_sampling.json) | 锁定连续特征、种子、目标采样比例和阶段输入输出。 |
| [data/catalog/stage3_samples_v1.json](../data/catalog/stage3_samples_v1.json) | 登记两套样本协议、分区及模型数值文件指纹。 |
| [docs/stage3_sampling.md](../docs/stage3_sampling.md) | 说明对级标签、时间窗口、分组规则、采样对照和复现入口。 |
| [outputs/reports/stage3_ranking_review_v1/README.md](../outputs/reports/stage3_ranking_review_v1/README.md) | 解释正例率变化、策略选择、概率误差和七模型跨期排序。 |
| [outputs/reports/stage3_ranking_review_v1/audit.json](../outputs/reports/stage3_ranking_review_v1/audit.json) | 登记时间界限、完整随访、输入指纹、七模型逐行复核及汇总指纹。 |
| [outputs/reports/stage3_ranking_review_v1/day_sensitivity.csv](../outputs/reports/stage3_ranking_review_v1/day_sensitivity.csv) | 按七个观测日分别排除当日购买，量化排名对购买集中的敏感性。 |
| [outputs/reports/stage3_ranking_review_v1/metrics.csv](../outputs/reports/stage3_ranking_review_v1/metrics.csv) | 比较自然与标准化 AP、固定预算、冻结阈值、Brier 及可靠性。 |
| [outputs/reports/stage3_ranking_review_v1/reliability.csv](../outputs/reports/stage3_ranking_review_v1/reliability.csv) | 记录按分数十分位划分的实际购买率、平均预测和支持量。 |
| [outputs/reports/stage3_ranking_review_v1/uncertainty.csv](../outputs/reports/stage3_ranking_review_v1/uncertainty.csv) | 记录用户配对重抽后的 AP、Brier 差值及区间。 |
| [outputs/reports/stage3_ranking_review_v1/validation_selection.json](../outputs/reports/stage3_ranking_review_v1/validation_selection.json) | 保存独立验证用户组、校准参数、决策阈值及采样策略选择。 |
| [outputs/reports/stage3_sampling_v1/README.md](../outputs/reports/stage3_sampling_v1/README.md) | 汇报真实样本分布、策略比较和前序成果验收。 |
| [outputs/reports/stage3_sampling_v1/audit.json](../outputs/reports/stage3_sampling_v1/audit.json) | 验收全部成熟标签、两个完整分区集合和分层取整。 |
| [outputs/reports/stage3_sampling_v1/previous_stage_regression.json](../outputs/reports/stage3_sampling_v1/previous_stage_regression.json) | 登记第二阶段独立源数据、矩阵和预测回归。 |
| [outputs/reports/stage3_sampling_v1/sampling_comparison.csv](../outputs/reports/stage3_sampling_v1/sampling_comparison.csv) | 记录自然分布验证与测试指标、训练处理计数和资源。 |
| [outputs/reports/stage3_sampling_v1/split_summary.csv](../outputs/reports/stage3_sampling_v1/split_summary.csv) | 按协议和集合登记样本、正例、对组和实际比例。 |
| [outputs/reports/stage3_sampling_v1/validation_selection.json](../outputs/reports/stage3_sampling_v1/validation_selection.json) | 记录验证集冻结策略与阈值，供测试评分复核。 |
| [scripts/review_temporal_ranking.py](../scripts/review_temporal_ranking.py) | 运行3.1控制实验及已发布模型的滚动排序和校准复核。 |
| [scripts/run_stage3_sampling.py](../scripts/run_stage3_sampling.py) | 读取新版本配置，运行样本构建和不平衡对照。 |
| [sql/review/temporal_candidates.sql](../sql/review/temporal_candidates.sql) | 为共享历史候选连接七日购买标签，按截点确定性输出。 |
| [src/user_behavior_analysis/dao/ranking_repository.py](../src/user_behavior_analysis/dao/ranking_repository.py) | 校验逐小时事件，重建成熟预测日样本并与原分割逐键核对。 |
| [src/user_behavior_analysis/dao/sampling_repository.py](../src/user_behavior_analysis/dao/sampling_repository.py) | 核验对级标签并物化两套完整分区，写回后检查键和分层。 |
| [src/user_behavior_analysis/models/sampling_models.py](../src/user_behavior_analysis/models/sampling_models.py) | 定义采样配置、协议与分区证据类型。 |
| [src/user_behavior_analysis/service/ranking_metrics.py](../src/user_behavior_analysis/service/ranking_metrics.py) | 计算共同正例率AP、固定预算精度、校准误差和配对区间。 |
| [src/user_behavior_analysis/service/ranking_policy.py](../src/user_behavior_analysis/service/ranking_policy.py) | 按用户隔离校准和决策验证，冻结策略及分类阈值。 |
| [src/user_behavior_analysis/service/rolling_models.py](../src/user_behavior_analysis/service/rolling_models.py) | 在移动时间截点应用既有模型并复核原测试概率。 |
| [src/user_behavior_analysis/service/sampling_strategies.py](../src/user_behavior_analysis/service/sampling_strategies.py) | 在训练数据上执行SMOTE、随机欠采样和类别权重。 |
| [src/user_behavior_analysis/service/stage3_ranking_review.py](../src/user_behavior_analysis/service/stage3_ranking_review.py) | 编排四日时间评估、逐日排除敏感性及完全可复现的汇总导出。 |
| [src/user_behavior_analysis/service/stage3_sampling.py](../src/user_behavior_analysis/service/stage3_sampling.py) | 拟合固定逻辑回归，冻结验证决策并输出比对指标和数据登记。 |
| [tests/integration/test_sampling_splits.py](../tests/integration/test_sampling_splits.py) | 检查跨截点用户商品对分组隔离和精确分层。 |
| [tests/unit/test_ranking_review.py](../tests/unit/test_ranking_review.py) | 验证时间边界、用户隔离、并列排名、校准与看板数据完整性。 |
| [tests/unit/test_sampling_strategies.py](../tests/unit/test_sampling_strategies.py) | 检查三种训练处理的保留、插值和权重规则。 |

<a id="s3_02"></a>
## 3.2 传统机器学习模型构建与调优

| 路径 | 用途 |
| --- | --- |
| [configs/stage3_traditional.json](../configs/stage3_traditional.json) | 登记样本版本、计算预算、种子和结果路径。 |
| [data/catalog/stage3_traditional_v1.json](../data/catalog/stage3_traditional_v1.json) | 登记冻结模型、测试概率与汇总报告的指纹。 |
| [docs/stage3_traditional.md](../docs/stage3_traditional.md) | 说明时间隔离、Optuna 选型、性能指标和复现。 |
| [outputs/reports/stage3_traditional_v1/README.md](../outputs/reports/stage3_traditional_v1/README.md) | 汇报 3.1 复核及三种传统模型的优势与局限。 |
| [outputs/reports/stage3_traditional_v1/audit.json](../outputs/reports/stage3_traditional_v1/audit.json) | 核对时间、样本量、验证冻结和测试概率读回。 |
| [outputs/reports/stage3_traditional_v1/model_comparison.csv](../outputs/reports/stage3_traditional_v1/model_comparison.csv) | 记录三家族基线及调优版本的分类指标和性能。 |
| [outputs/reports/stage3_traditional_v1/optuna_trials.csv](../outputs/reports/stage3_traditional_v1/optuna_trials.csv) | 记录全部 36 次试验参数、ROC-AUC 和拟合资源。 |
| [outputs/reports/stage3_traditional_v1/stage31_review.json](../outputs/reports/stage3_traditional_v1/stage31_review.json) | 登记复跑的划分、标签、指标与第二阶段回归。 |
| [outputs/reports/stage3_traditional_v1/validation_selection.json](../outputs/reports/stage3_traditional_v1/validation_selection.json) | 登记按验证 AUC 选出的模型及按验证 F1 冻结的阈值。 |
| [scripts/run_traditional_models.py](../scripts/run_traditional_models.py) | 按配置运行三种分类器、调优、冻结和时间测试。 |
| [src/user_behavior_analysis/dao/traditional_repository.py](../src/user_behavior_analysis/dao/traditional_repository.py) | 验证时间样本、特征边界与测试概率文件。 |
| [src/user_behavior_analysis/models/traditional_models.py](../src/user_behavior_analysis/models/traditional_models.py) | 定义建模配置、时间划分和矩阵标签。 |
| [src/user_behavior_analysis/service/stage3_traditional.py](../src/user_behavior_analysis/service/stage3_traditional.py) | 编排训练、验证冻结、测试评分和审计。 |
| [src/user_behavior_analysis/service/traditional_tuning.py](../src/user_behavior_analysis/service/traditional_tuning.py) | 实现三种 CPU 分类器及基于验证 AUC 的 Optuna。 |
| [tests/integration/test_traditional_models.py](../tests/integration/test_traditional_models.py) | 运行三种模型及 Optuna 的小数据试验。 |
| [tests/unit/test_traditional_boundaries.py](../tests/unit/test_traditional_boundaries.py) | 验证模型入口拒绝重叠标签窗口或未来特征。 |

<a id="s3_03"></a>
## 3.3 深度学习模型构建与优化

| 路径 | 用途 |
| --- | --- |
| [configs/stage3_advanced.json](../configs/stage3_advanced.json) | 声明两部分的输入、输出、结构、训练和解释预算。 |
| [data/catalog/stage3_deep_v1.json](../data/catalog/stage3_deep_v1.json) | 登记序列权重、词表、预处理、冻结 DIN 和测试预测。 |
| [docs/stage3_advanced.md](../docs/stage3_advanced.md) | 说明序列、时间隔离、融合、SHAP 和运行入口。 |
| [outputs/reports/stage3_deep_v1/README.md](../outputs/reports/stage3_deep_v1/README.md) | 记录六种深度变体及与传统模型的对照结论。 |
| [outputs/reports/stage3_deep_v1/audit.json](../outputs/reports/stage3_deep_v1/audit.json) | 记录三个时间分割、历史上界、预算与验证支持。 |
| [outputs/reports/stage3_deep_v1/epochs.csv](../outputs/reports/stage3_deep_v1/epochs.csv) | 记录每轮优化、学习率和验证 AUC。 |
| [outputs/reports/stage3_deep_v1/model_comparison.csv](../outputs/reports/stage3_deep_v1/model_comparison.csv) | 对比完整验证和时间测试性能。 |
| [outputs/reports/stage3_deep_v1/validation_selection.json](../outputs/reports/stage3_deep_v1/validation_selection.json) | 冻结验证 AUC 选型和 F1 阈值。 |
| [scripts/run_stage3_advanced.py](../scripts/run_stage3_advanced.py) | 运行深度模型或融合阶段并生成验收产物。 |
| [src/user_behavior_analysis/dao/sequence_repository.py](../src/user_behavior_analysis/dao/sequence_repository.py) | 核验时间、序列和候选类目，建立训练词表。 |
| [src/user_behavior_analysis/models/sequence_models.py](../src/user_behavior_analysis/models/sequence_models.py) | 定义序列批、词表和试验配置。 |
| [src/user_behavior_analysis/service/sequence_networks.py](../src/user_behavior_analysis/service/sequence_networks.py) | 实现按小时池化的 GRU 和 LSTM，以及 DIN 多头变体。 |
| [src/user_behavior_analysis/service/sequence_training.py](../src/user_behavior_analysis/service/sequence_training.py) | 实现欠采样、梯度裁剪、衰减、早停与概率评分。 |
| [src/user_behavior_analysis/service/stage3_deep.py](../src/user_behavior_analysis/service/stage3_deep.py) | 编排验证选择、模型封存和全量时间测试。 |
| [tests/integration/test_advanced_models.py](../tests/integration/test_advanced_models.py) | 测试序列训练、训练期冻结、用户隔离与 SHAP 加和。 |

<a id="s3_04"></a>
## 3.4 模型融合与可解释性分析

| 路径 | 用途 |
| --- | --- |
| [data/catalog/stage3_ensemble_v1.json](../data/catalog/stage3_ensemble_v1.json) | 登记融合器、来源清单、测试预测及汇总报告指纹。 |
| [outputs/reports/stage3_ensemble_v1/README.md](../outputs/reports/stage3_ensemble_v1/README.md) | 汇总融合验证、SHAP、错误画像及场景局限。 |
| [outputs/reports/stage3_ensemble_v1/audit.json](../outputs/reports/stage3_ensemble_v1/audit.json) | 记录传统重放、用户聚类区间及解释加和误差。 |
| [outputs/reports/stage3_ensemble_v1/din_shap.csv](../outputs/reports/stage3_ensemble_v1/din_shap.csv) | 记录 DIN 分组 SHAP 的幅度与分位数。 |
| [outputs/reports/stage3_ensemble_v1/din_shap.svg](../outputs/reports/stage3_ensemble_v1/din_shap.svg) | 展示 DIN 分组 SHAP 图。 |
| [outputs/reports/stage3_ensemble_v1/error_profiles.csv](../outputs/reports/stage3_ensemble_v1/error_profiles.csv) | 汇总正确分类、误报与漏报的标准化特征画像。 |
| [outputs/reports/stage3_ensemble_v1/logistic_coefficients.csv](../outputs/reports/stage3_ensemble_v1/logistic_coefficients.csv) | 汇总标准化逻辑回归系数和赔率倍数。 |
| [outputs/reports/stage3_ensemble_v1/model_comparison.csv](../outputs/reports/stage3_ensemble_v1/model_comparison.csv) | 对比三个基模型、等权平均和 Stacking。 |
| [outputs/reports/stage3_ensemble_v1/slice_metrics.csv](../outputs/reports/stage3_ensemble_v1/slice_metrics.csv) | 按训练期用户和商品支持量报告测试指标。 |
| [outputs/reports/stage3_ensemble_v1/validation_selection.json](../outputs/reports/stage3_ensemble_v1/validation_selection.json) | 冻结用户隔离、二层拟合与测试前选择。 |
| [outputs/reports/stage3_ensemble_v1/xgboost_shap.csv](../outputs/reports/stage3_ensemble_v1/xgboost_shap.csv) | 记录 XGBoost TreeSHAP 的幅度与分位数。 |
| [outputs/reports/stage3_ensemble_v1/xgboost_shap.svg](../outputs/reports/stage3_ensemble_v1/xgboost_shap.svg) | 展示 XGBoost 原生 TreeSHAP 图。 |
| [scripts/score_stage3_traditional.py](../scripts/score_stage3_traditional.py) | 启动独立传统模型进程评分，避免原生线程库冲突。 |
| [src/user_behavior_analysis/service/ensemble_diagnostics.py](../src/user_behavior_analysis/service/ensemble_diagnostics.py) | 划分二层验证用户，汇总冷启动、长尾和错误画像。 |
| [src/user_behavior_analysis/service/ensemble_explanations.py](../src/user_behavior_analysis/service/ensemble_explanations.py) | 计算 DIN 分组 SHAP，生成两种 SHAP 的汇总图。 |
| [src/user_behavior_analysis/service/ensemble_traditional.py](../src/user_behavior_analysis/service/ensemble_traditional.py) | 重放传统基线和 3.2 预测，计算 TreeSHAP 与系数。 |
| [src/user_behavior_analysis/service/stage3_ensemble.py](../src/user_behavior_analysis/service/stage3_ensemble.py) | 编排用户隔离的 Stacking、测试、解释和核验。 |

<a id="s3_05"></a>
## 3.5 业务落地模拟与模型看板

| 路径 | 用途 |
| --- | --- |
| [configs/stage3_business.json](../configs/stage3_business.json) | 冻结历史回放数据、分流种子、实验功效和收益情景。 |
| [docs/stage3_business.md](../docs/stage3_business.md) | 记录 A/B 设计、看板口径和独立复现方法。 |
| [outputs/reports/stage3_business_v1/README.md](../outputs/reports/stage3_business_v1/README.md) | 汇报历史等预算命中、用户分流、实验周期和假设收益。 |
| [outputs/reports/stage3_business_v1/audit.json](../outputs/reports/stage3_business_v1/audit.json) | 保存冻结输入指纹、历史回放、功效与收益场景。 |
| [outputs/reports/stage3_business_v1/dashboard.json](../outputs/reports/stage3_business_v1/dashboard.json) | 公开模型看板的范围索引、分组指标、匿名解释和业务摘要。 |
| [outputs/reports/stage3_business_v1/views/activity_1__13230.json](../outputs/reports/stage3_business_v1/views/activity_1__13230.json) | 保存低活跃 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_1__1863.json](../outputs/reports/stage3_business_v1/views/activity_1__1863.json) | 保存低活跃 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_1__5027.json](../outputs/reports/stage3_business_v1/views/activity_1__5027.json) | 保存低活跃 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_1__all.json](../outputs/reports/stage3_business_v1/views/activity_1__all.json) | 保存低活跃 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_1__other.json](../outputs/reports/stage3_business_v1/views/activity_1__other.json) | 保存低活跃 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_2__13230.json](../outputs/reports/stage3_business_v1/views/activity_2__13230.json) | 保存中活跃 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_2__1863.json](../outputs/reports/stage3_business_v1/views/activity_2__1863.json) | 保存中活跃 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_2__5027.json](../outputs/reports/stage3_business_v1/views/activity_2__5027.json) | 保存中活跃 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_2__all.json](../outputs/reports/stage3_business_v1/views/activity_2__all.json) | 保存中活跃 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_2__other.json](../outputs/reports/stage3_business_v1/views/activity_2__other.json) | 保存中活跃 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_3__13230.json](../outputs/reports/stage3_business_v1/views/activity_3__13230.json) | 保存高活跃 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_3__1863.json](../outputs/reports/stage3_business_v1/views/activity_3__1863.json) | 保存高活跃 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_3__5027.json](../outputs/reports/stage3_business_v1/views/activity_3__5027.json) | 保存高活跃 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_3__all.json](../outputs/reports/stage3_business_v1/views/activity_3__all.json) | 保存高活跃 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/activity_3__other.json](../outputs/reports/stage3_business_v1/views/activity_3__other.json) | 保存高活跃 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/all__13230.json](../outputs/reports/stage3_business_v1/views/all__13230.json) | 保存全部用户 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/all__1863.json](../outputs/reports/stage3_business_v1/views/all__1863.json) | 保存全部用户 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/all__5027.json](../outputs/reports/stage3_business_v1/views/all__5027.json) | 保存全部用户 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/all__all.json](../outputs/reports/stage3_business_v1/views/all__all.json) | 保存全部用户 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/all__other.json](../outputs/reports/stage3_business_v1/views/all__other.json) | 保存全部用户 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/at_risk_proxy__13230.json](../outputs/reports/stage3_business_v1/views/at_risk_proxy__13230.json) | 保存风险代理 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/at_risk_proxy__1863.json](../outputs/reports/stage3_business_v1/views/at_risk_proxy__1863.json) | 保存风险代理 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/at_risk_proxy__5027.json](../outputs/reports/stage3_business_v1/views/at_risk_proxy__5027.json) | 保存风险代理 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/at_risk_proxy__all.json](../outputs/reports/stage3_business_v1/views/at_risk_proxy__all.json) | 保存风险代理 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/at_risk_proxy__other.json](../outputs/reports/stage3_business_v1/views/at_risk_proxy__other.json) | 保存风险代理 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/high_value_proxy__13230.json](../outputs/reports/stage3_business_v1/views/high_value_proxy__13230.json) | 保存高价值代理 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/high_value_proxy__1863.json](../outputs/reports/stage3_business_v1/views/high_value_proxy__1863.json) | 保存高价值代理 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/high_value_proxy__5027.json](../outputs/reports/stage3_business_v1/views/high_value_proxy__5027.json) | 保存高价值代理 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/high_value_proxy__all.json](../outputs/reports/stage3_business_v1/views/high_value_proxy__all.json) | 保存高价值代理 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/high_value_proxy__other.json](../outputs/reports/stage3_business_v1/views/high_value_proxy__other.json) | 保存高价值代理 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/potential_proxy__13230.json](../outputs/reports/stage3_business_v1/views/potential_proxy__13230.json) | 保存潜力代理 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/potential_proxy__1863.json](../outputs/reports/stage3_business_v1/views/potential_proxy__1863.json) | 保存潜力代理 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/potential_proxy__5027.json](../outputs/reports/stage3_business_v1/views/potential_proxy__5027.json) | 保存潜力代理 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/potential_proxy__all.json](../outputs/reports/stage3_business_v1/views/potential_proxy__all.json) | 保存潜力代理 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/potential_proxy__other.json](../outputs/reports/stage3_business_v1/views/potential_proxy__other.json) | 保存潜力代理 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/seen__13230.json](../outputs/reports/stage3_business_v1/views/seen__13230.json) | 保存训练已见用户 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/seen__1863.json](../outputs/reports/stage3_business_v1/views/seen__1863.json) | 保存训练已见用户 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/seen__5027.json](../outputs/reports/stage3_business_v1/views/seen__5027.json) | 保存训练已见用户 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/seen__all.json](../outputs/reports/stage3_business_v1/views/seen__all.json) | 保存训练已见用户 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/seen__other.json](../outputs/reports/stage3_business_v1/views/seen__other.json) | 保存训练已见用户 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/unseen__13230.json](../outputs/reports/stage3_business_v1/views/unseen__13230.json) | 保存训练未见用户 × 类目 13230的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/unseen__1863.json](../outputs/reports/stage3_business_v1/views/unseen__1863.json) | 保存训练未见用户 × 类目 1863的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/unseen__5027.json](../outputs/reports/stage3_business_v1/views/unseen__5027.json) | 保存训练未见用户 × 类目 5027的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/unseen__all.json](../outputs/reports/stage3_business_v1/views/unseen__all.json) | 保存训练未见用户 × 全部类目的七个模型和八个时间口径。 |
| [outputs/reports/stage3_business_v1/views/unseen__other.json](../outputs/reports/stage3_business_v1/views/unseen__other.json) | 保存训练未见用户 × 其他类目合计的七个模型和八个时间口径。 |
| [outputs/reports/stage3_model_assessment_v1/README.md](../outputs/reports/stage3_model_assessment_v1/README.md) | 营销模型、推荐规则及时间敏感性补充复核。 |
| [outputs/reports/stage3_model_assessment_v1/assessment_evidence.json](../outputs/reports/stage3_model_assessment_v1/assessment_evidence.json) | 记录等预算对照、XGBoost 学习曲线、匿名误差及 CPU 实测。 |
| [scripts/replay_decisions.py](../scripts/replay_decisions.py) | 从原始 CSV 重新拟合树模型并检验四个窗口的命中数。 |
| [scripts/run_stage3_business.py](../scripts/run_stage3_business.py) | 从已登记时间样本运行 A/B 模拟和模型看板汇总。 |
| [src/user_behavior_analysis/assets/model/index.html](../src/user_behavior_analysis/assets/model/index.html) | 提供模型评估、阈值、分群、SHAP 和 A/B 模拟入口。 |
| [src/user_behavior_analysis/assets/model/model.css](../src/user_behavior_analysis/assets/model/model.css) | 维护模型看板的交互控件、图表和响应式布局。 |
| [src/user_behavior_analysis/assets/model/model.js](../src/user_behavior_analysis/assets/model/model.js) | 实现筛选、对照、下钻、图表及 CSV 导出。 |
| [src/user_behavior_analysis/dao/decision_repository.py](../src/user_behavior_analysis/dao/decision_repository.py) | 绑定指纹及三键并生成与七日标签一致的日度结果。 |
| [src/user_behavior_analysis/service/business_simulation.py](../src/user_behavior_analysis/service/business_simulation.py) | 实现等预算历史选品、用户分流、配对区间及收益敏感性。 |
| [src/user_behavior_analysis/service/model_dashboard_explanations.py](../src/user_behavior_analysis/service/model_dashboard_explanations.py) | 生成 TreeSHAP 蜂群、依赖、方向统计与去标识局部解释。 |
| [src/user_behavior_analysis/service/model_dashboard_metrics.py](../src/user_behavior_analysis/service/model_dashboard_metrics.py) | 生成精确分类、校准、Top-K、日度和分群诊断。 |
| [src/user_behavior_analysis/service/ranking_publication.py](../src/user_behavior_analysis/service/ranking_publication.py) | 检查复核证据指纹与候选规模，生成看板的跨日对照数据。 |
| [src/user_behavior_analysis/service/stage3_business.py](../src/user_behavior_analysis/service/stage3_business.py) | 编排 3.5 全量回放、实验规划与经指纹记录的公开供数。 |
| [tests/unit/test_business_simulation.py](../tests/unit/test_business_simulation.py) | 验证等预算排序、功效计算、分数并列和单类别边界。 |

<a id="s4_01"></a>
## 4.1 代码工程化封装

| 路径 | 用途 |
| --- | --- |
| [docs/stage4/purchase_api.md](../docs/stage4/purchase_api.md) | 说明输入契约、时间边界、校准、完整训练与无标签推断示例。 |
| [examples/__init__.py](../examples/__init__.py) | 提供可运行购买预测示例的项目内导入入口。 |
| [examples/purchase_workflow.py](../examples/purchase_workflow.py) | 在临时合成 CSV 上演示训练、持久化、读取与推断。 |
| [outputs/reports/stage4_v1/api_replay.json](../outputs/reports/stage4_v1/api_replay.json) | 登记三个成熟截点逐键核验、全测试分数差异及未成熟截点评分量。 |
| [scripts/audit_purchase_api.py](../scripts/audit_purchase_api.py) | 从登记源重建并逐行核对第三阶段产物和第四阶段预测。 |
| [scripts/verify_purchase_package.py](../scripts/verify_purchase_package.py) | 构建并安装 wheel，在独立导入路径运行示例，可生成带校验值的发布附件。 |
| [src/user_behavior_analysis/api/purchase.py](../src/user_behavior_analysis/api/purchase.py) | 集中导出 CSV 数据源、样本、模型、训练及推断接口。 |
| [src/user_behavior_analysis/assets/purchase/prior_features.sql](../src/user_behavior_analysis/assets/purchase/prior_features.sql) | 在历史候选上计算 16 个部署比例特征，供研究回测与包内推断共用。 |
| [src/user_behavior_analysis/dao/purchase_events.py](../src/user_behavior_analysis/dao/purchase_events.py) | 校验只读事件 CSV、保留小时重复次数并管理临时 Parquet。 |
| [src/user_behavior_analysis/service/purchase_features.py](../src/user_behavior_analysis/service/purchase_features.py) | 从已观测区间构建历史特征及独立的七日成熟标签。 |
| [src/user_behavior_analysis/service/purchase_model.py](../src/user_behavior_analysis/service/purchase_model.py) | 训练自然逻辑回归并冻结校准映射、分类阈值与可推断日期。 |
| [tests/integration/test_purchase_api.py](../tests/integration/test_purchase_api.py) | 检查未来变量隔离、候选、重复次数、模型成熟与输入契约。 |

<a id="s4_02"></a>
## 4.2 项目文档与汇报材料

| 路径 | 用途 |
| --- | --- |
| [docs/stage4/project_brief.docx](../docs/stage4/project_brief.docx) | 按原模板交付可编辑的一页项目简报。 |
| [docs/stage4/project_brief.md](../docs/stage4/project_brief.md) | 汇总业务结论、采用方案、可复用方法、边界和下一步。 |
| [docs/stage4/project_brief.pdf](../docs/stage4/project_brief.pdf) | 查看与打印一页简报。 |
| [docs/stage4/project_briefing.pdf](../docs/stage4/project_briefing.pdf) | 直接在浏览器阅读项目汇报。 |
| [docs/stage4/project_briefing.pptx](../docs/stage4/project_briefing.pptx) | 提供面向业务的可编辑六页演示及逐页讲者备注。 |
| [docs/stage4/project_report.md](../docs/stage4/project_report.md) | 汇总四阶段方法、数据、七模型指标、业务建议与复现边界。 |
| [docs/stage4/project_report.pdf](../docs/stage4/project_report.pdf) | 提供含来源链接、便于分享和打印的项目总报告。 |
| [docs/stage4/technical_talk.pdf](../docs/stage4/technical_talk.pdf) | 直接在浏览器阅读技术分享。 |
| [docs/stage4/technical_talk.pptx](../docs/stage4/technical_talk.pptx) | 提供面向工程的可编辑七页演示及逐页讲者备注。 |

<a id="s4_03"></a>
## 4.3 项目复盘与总结

| 路径 | 用途 |
| --- | --- |
| [docs/stage4/retrospective.md](../docs/stage4/retrospective.md) | 梳理关键问题、处理证据、剩余边界与分优先级验收条件。 |

<a id="s4_04"></a>
## 4.4 成果提交与展示

| 路径 | 用途 |
| --- | --- |
| [docs/stage4/index.html](../docs/stage4/index.html) | 发布项目汇报、技术演示及报告和复现入口。 |
| [docs/stage4/release.md](../docs/stage4/release.md) | 记录 v1.0.0 的交付、两类受众的展示路线与验收依据。 |
| [scripts/build_offline.py](../scripts/build_offline.py) | 打包可从本地直接打开的看板与交付材料。 |
