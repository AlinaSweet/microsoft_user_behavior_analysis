# 第一阶段当前复核

四项任务为工程环境与版本管理、文献与技术栈、全量清洗、压缩与中间表。
[第一阶段实测记录](../outputs/reports/stage1/audit.json)列出数据、分区、预处理和研究检查结果。

证据含完整质量门禁、真实Dask worker、原始CSV与产物指纹、全部聚合关系、异常阈值和文献检查。
[清洗测量](../outputs/reports/stage1_step3/README.md)与[压缩测量](../outputs/reports/stage1_step4/README.md)保留当时原值。
历史归并事件用作回归对照；当前第二阶段使用全部有效记录，详见[重复值政策](duplicate_policy.md)。

重新核验时必须使用未存在的目录：

```bash
PYTHONPATH=src .venv/bin/python scripts/audit_stage1.py \
  --output-dir outputs/reports/stage1_audit_YYYYMMDD_NN
```


早期审计中的日志路径对应历史快照。需要查看原始输出时，可从 Git 提交 `e8037a7` 按原路径取回。
