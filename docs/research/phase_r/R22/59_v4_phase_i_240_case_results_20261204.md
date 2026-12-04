# R22-V4 Phase I：240-case Native CUDA 确认矩阵结果

**日期：** 2026-12-04
**阶段状态：** `EXECUTED / EVALUABLE / TARGET_PRESENT_GATE_PASS / H0_GATE_FAIL / PERFORMANCE_VERIFIED=false`

## 结论摘要

冻结矩阵已完成，240/240 个 case 均为 `EVALUATED`，完整 compact archive 集通过 SHA/CRC、case identity 和评价行校验。分析器状态为 `EVALUABLE_ARCHIVE_SET`，没有归档失败或配对问题。

目标存在条件下，主要比较 `M1_CAUSAL_PREFIX − Fixed D3` 通过冻结的位置筛选和检测覆盖非劣门：位置误差差为 **−18.738 m**，95% seed-cluster bootstrap-t 区间为 **[−20.344, −17.245] m**；检测覆盖差为 **−0.322 个百分点**，95% paired-t 区间为 **[−0.520, −0.124] 个百分点**。负位置差有利于 M1，检测差满足 −1.0 pp 非劣界值。

独立 H0 条件没有任何方法通过冻结门：六个方法条件的假 Detection seed 事件率和假确认航迹 seed 事件率均为 **30/30（100%）**，单侧 exact 95% 上界均为1.0，高于严格小于10%的上限。因此，矩阵结果支持一个有条件的位置精度收益，但**不支持总体 GMTI 工作点通过**；任何 CUT hit fraction 都不应解释成全系统 Pfa。

## 固定身份与范围

| 项目 | 身份 |
|---|---|
| 分支 | `codex/unknown-system-error-next-stage` |
| 冻结设计 SHA-256 | `5f3cfa00f0409ea0129fea24b799bab8b6648cad2790d3accfe0c9399fb68455` |
| 确认性 registry SHA-256 | `46b5c962624f7cbdd76aa502feeed6f6051a6cf0db8c0df509466c1f57f10e23` |
| 本地 seed registry 规范化 SHA-256 | `ec73bb776882a25cde4250d0092fec24157b7d38aaea6961729a909f1826abfd` |
| Stage2 binary SHA-256 | `47fa5ec34ca15cdc4edeb35226eefa941a78ee344aa2311e5e7984c811dcb40f` |
| Production binary SHA-256 | `adef89d1d3776864a5cddf36eacdd852eff495ae33cdf989642eef7eb4d7f78e` |
| CUDA UUID | `GPU-a424cfba-0a51-fa83-c922-973306e571a5` |
| 研究总纲 blob | `e637e3769bde7814298ff012d0f42301884e2985`（未修改） |

设计为30个 target-present seed × 3个速度 × 2个时延，共180例；另有30个独立 H0 seed × 2个时延，共60例。条件为 SNR 20 dB、beam 50、10个处理周期；target-present 每场景20个目标。分析器只做 CPU 归档读取和统计，没有运行 CUDA 或 AI。

## 杂波与生产执行证据

Stage2 报告确认240/240个 case 均通过连续面积地杂波 gate。每例均记录 **1,300 packets、6,508,782 samples**；实测平均功率范围为 **0.022278–0.023216**，lag-1 相关范围为 **0.979985–0.980017**。报告的 ground-range 覆盖为 **84,286.713–85,289.214 m**，对应配置距离窗 `[84,500, 85,500] m`。本结论来自 Stage2 测量字段，不是从 `area_enabled=true` 推断。

240个 case 的 Stage2 和 Production binary SHA 一致。checkpoint 中240例均为 `EVALUATED`；3个 case 曾因进程中断、未形成完整 V4 case manifest 而失败，随后各自以 attempt_002 重试并完成。seed1933023、0.5 m/s、0 ns 的119 MB失败 raw 已在验证 attempt_002 receipt、compact SHA 和 ZIP CRC 后清理，逐文件大小与 SHA 清单保存在[中断清理台账](evidence/v4_phase_i/interrupted_attempts/confirmatory__seed_1933023__vr_0d5__snr_20__delay_0ns__targets_20__periods_10__attempt_001_cleanup.json)；另外两个中断 attempt 的精简审计/manifest仍保留在本地checkpoint目录。Phase I完成后，4组不具科研性能可评价性的2026-09路径/冒烟scratch结果、旧pytest缓存和非运行时构建对象已定向清理，回收约67.1 MB，同时保留实际运行矩阵的Stage2/Production二进制、全部240份归档及审计。清理台账见[存储清理记录](evidence/v4_phase_i/phase_i_storage_cleanup_20261204.json)。

### 源码身份边界

每个归档记录的执行 commit 分布为：`f7f189171f5ab1aaeecc010bf565c4aef75a60c1`（100例）、`72291e38bdea795b940f4a14c633d5b15c2a484a`（139例）、`f94dc43038763809413c25c885be0a99146fd9f8`（1例）。registry 冻结20个源码文件的身份；每个 `r22_run_manifest` 记录其中17个文件。239例的这17项均与冻结 registry 一致；唯一例外是 H0 seed1936001、0 ns 的 `scripts/phase_r/r22_compact_archive.py`。该提交间差异涉及 H0 空关联表和归档成员根识别；Production binary、Stage2 binary和实验参数仍与其他 case 一致。3个未写入 per-case source map 的编排文件为 confirmatory executor、statistics 和 execution plan；其身份由 registry SHA、执行 commit 和 dirty-tree 记录提供，未逐 case 嵌入 run manifest。审查时应保留这一身份边界，不能把整个矩阵说成单一 commit 执行。

## 目标存在条件：冻结主终点

主要方法为周期因果 `M1_CAUSAL_PREFIX` 与冻结 `Fixed D3`。每速度每 seed 有200个计划目标周期机会；位置误差只在两个方法共同正确关联的机会中计算，并以30个 seed 为推断单位。每个速度的最小共同成功数均高于批准的10：0.5、2.5、6.7 m/s分别为103、120、114。

| 速度 | M1 共同成功 RMSE 均值 (m) | Fixed D3 共同成功 RMSE 均值 (m) | M1−Fixed D3 (m) | seed间最小共同成功数 |
|---:|---:|---:|---:|---:|
| 0.5 m/s | 55.055 | 69.627 | −14.572 | 103 |
| 2.5 m/s | 42.613 | 62.106 | −19.493 | 120 |
| 6.7 m/s | 46.403 | 68.551 | −22.149 | 114 |

冻结位置主终点对每 seed 等权平均三个速度层的共同成功 RMSE 差：

| 端点 | 结果 | 冻结门 | 判定 |
|---|---:|---:|---|
| 位置差 M1−Fixed D3 | −18.738 m；95% CI `[−20.344, −17.245]` m | Scheme A；MDE 3 m；seed-cluster studentized bootstrap-t，10,000次，PCG64 seed 22029 | `PASS` |
| Detection coverage | M1 `12,867/18,000` = 71.483%；Fixed D3 `12,925/18,000` = 71.806%；差 −0.322 pp；95% paired-t CI `[−0.520, −0.124]` pp | 下限严格高于 −1.0 pp | `PASS` |
| 已确认目标航迹周期覆盖 | 差 0.000 pp；30个 seed；观测方差为0，区间端点为空 | `DESCRIPTIVE_ONLY` | 仅描述，不作非劣推断 |

目标存在条件下的联合筛选门为 `PASS`。这不表示无条件检测率提高，也不替代 H0 门。

## 独立 H0 条件：冻结假警门未通过

H0 主端点以独立 seed 为单位，定义为10个有效 beam-50 周期中至少出现一次冻结后处理 false Detection。另一个门统计每个 seed 是否出现至少一个唯一 false confirmed TrackManager ID。每个列出的方法条件均有30个完整、可评价 seed；两个事件端点均为30/30，单侧 exact 95% 上界为1.000，冻结上限为严格小于0.10。

| 方法 / 时延 | 假 Detection seed事件 | 每seed假Detection均值（10周期） | 假确认航迹seed事件 | 每seed假确认航迹均值 |
|---|---:|---:|---:|---:|
| A0 / 0 ns | 30/30；UCB 1.000，`FAIL` | 94.87 | 30/30；UCB 1.000，`FAIL` | 19.77 |
| C0 / +4 ns | 30/30；UCB 1.000，`FAIL` | 112.83 | 30/30；UCB 1.000，`FAIL` | 24.83 |
| Fixed D3 / +4 ns | 30/30；UCB 1.000，`FAIL` | 96.17 | 30/30；UCB 1.000，`FAIL` | 19.93 |
| Huber D3 prefix / +4 ns | 30/30；UCB 1.000，`FAIL` | 95.40 | 30/30；UCB 1.000，`FAIL` | 20.00 |
| M1 causal prefix / +4 ns | 30/30；UCB 1.000，`FAIL` | 95.20 | 30/30；UCB 1.000，`FAIL` | 19.77 |
| PK Known / +4 ns | 30/30；UCB 1.000，`FAIL` | 94.83 | 30/30；UCB 1.000，`FAIL` | 19.80 |

这不是全系统 Pfa 估计：实验只覆盖单一 beam 和指定十周期 H0 场景。CUT 数量与 hit fraction 空间相关，按冻结协议仅作描述性补充。由于 A0/0 ns 同样30/30发生 H0 事件，当前证据显示此工作点存在不依赖 +4 ns 通道误差的假警/假航迹问题；它削弱了“位置改善即总体 GMTI 改善”的解释。

## 科研判断与停止建议

1. **未知延迟估计的筛选证据：** M1 相对冻结 Fixed D3 的位置差达到批准的3 m MDE，检测覆盖满足1 pp非劣门；在本仿真条件内存在可复现的目标定位收益。
2. **总体任务质量：** 所有方法的 H0 seed 事件门均失败，假确认航迹同样30/30。当前不能宣称任何方法达到冻结的综合筛选标准或具备可接受的假警表现。
3. **研究方向：** 该结果支持保留确定性、物理约束的周期前缀误差估计作为候选能力；同时应先审查 H0 中 Detection→cluster→TrackManager 的假警来源与门限口径。它不证明复杂杂波建模是根因，也不证明 AI 有必要。`AI_ENTRY_GATE` 不因本结果自动开启。
4. **停止条件：** 本240-case Phase I 已结束，不追加 seed、不重跑矩阵、不启动 CUDA 修复实验。下一步先进行固定 H0 证据的独立审查，再由用户决定是否开展有界的假警根因诊断。

## 交付与复现入口

- [冻结 case registry](evidence/v4_phase_i/confirmatory_case_registry_streaming_resume_20261203_attempt003.json)
- [240-case 最终执行与杂波身份审计](evidence/v4_phase_i/phase_i_final_execution_audit_20261204.json)
- [统计结果 JSON](evidence/v4_phase_i/analysis_final/r22_v4_confirmatory_analysis.json)
- [seed级位置/检测结果 CSV](evidence/v4_phase_i/analysis_final/r22_v4_seed_level_primary.csv)
- [H0 seed级结果 CSV](evidence/v4_phase_i/analysis_final/r22_v4_h0_seed_results.csv)
- 本机 checkpoint：`outputs/r22_v4_confirmatory_phase_i_20261130_attempt_002/confirmatory_checkpoint.json`；SHA-256 记录在执行审计 JSON。完整240份 compact archive 与 archive-set receipt 留存在同一 `outputs/.../archives/` 目录，不提交到 Git；GitHub 快照包含结果、逐 case archive 哈希和审计，不包含二进制 archives。

在仓库根目录可重跑冻结统计分析：

```bash
python3 scripts/phase_r/analyze_r22_v4_confirmatory_matrix.py \
  --registry docs/research/phase_r/R22/evidence/v4_phase_i/confirmatory_case_registry_streaming_resume_20261203_attempt003.json \
  --checkpoint outputs/r22_v4_confirmatory_phase_i_20261130_attempt_002/confirmatory_checkpoint.json \
  --output-dir docs/research/phase_r/R22/evidence/v4_phase_i/analysis_final \
  --archive-root outputs/r22_v4_confirmatory_phase_i_20261130_attempt_002/archives
```

归档包未上传，因此仅凭 GitHub 快照不能独立解压复核原始 Production 成员；ChatGPT 审查请求会要求对这一限制明确标记 `NOT_VERIFIED`，不得声称已读原始 IQ 或全量二进制归档。
