# PGRCC 项目存储清理记录

日期：2026-12-07
范围：当前研究 worktree 的可再生历史实验产物；不涉及真实雷达原始数据。

## 已清理

删除目录：

```text
outputs/r22_v3_2_screening_20261106/archives/screening/
```

- 删除 289 个可按冻结 seed、配置和代码重新生成的 V3.2 case ZIP。
- 逻辑大小：1,556,318,115 bytes；文件系统分配：1,556,905,984 bytes。
- 保留 V3.2 的冻结设计、矩阵清单、分析结果、逐方法覆盖与失败汇总、归档 SHA 索引、审查证据及报告：
  `docs/research/phase_r/R22/evidence/v3_2_screening_20261106/`、
  `docs/research/phase_r/R22/25_v3_2_identity_closed_screening_contract_20261106.md`、
  `docs/research/phase_r/R22/27_v3_2_screening_execution_report_20261109.md`、
  `docs/research/phase_r/R22/28_v3_2_preliminary_direction_assessment_20261109.md`。
- 清理前检查确认目标目录只有这 289 个普通 ZIP 文件，无符号链接、无其他类型文件。

## 保留

- 当前 R22-V4 Phase I 240-case 结果归档，供当前 H0 假警链审查使用。
- R23 实测研究报告、manifest 和轻量统计证据。
- 已验证的 P0 compact ZIP（17,603,158 bytes）。
- 工作树中的既有用户改动 `docs/research/phase_r/R22/evidence/v4_phase_h/resource_budget_20261128.json` 未触碰。

## 经用户批准删除的 P0 完整 ZIP

- 用户于 2026-12-07 明确批准删除该完整原件。
- 删除路径：`outputs/r22_v4_p0_seed1937003_20261123/archives/engineering/engineering__seed_1937003__vr_2d5__snr_20__delay_4ns__targets_20__periods_10__attempt_001.zip`。
- 删除大小：13,037,254,578 logical bytes；13,037,264,896 allocated bytes。
- 同案例的 17,603,158-byte compact ZIP、报告、manifest 和分析证据保留。完整原始包中的其他中间数组和过程文件已不再可用。

## 容量复测

- 删除后 active worktree：4,338,257,920 bytes。
- 删除后外层 PGRCC 项目目录（含共享 Git 元数据及外层 outputs）：4,917,141,504 bytes，低于 5,000,000,000-byte 目标约 82.9 MB。
- 共享项目文件系统删除后首次复测可用 19,636,232,192 bytes；项目目录容量下降约 13.04 GB。
- 实测数据卷只读且余量不足以转存该 ZIP；本次按用户批准直接删除，没有复制到其他位置。

## 状态

`COMPLETED / PROJECT_BELOW_5GB`
