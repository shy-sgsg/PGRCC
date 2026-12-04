# PGRCC R22-V4 Phase I：240-case 确认矩阵独立科研审查

## 审查快照

| 项目 | 身份 |
|---|---|
| 仓库 | [shy-sgsg/PGRCC](https://github.com/shy-sgsg/PGRCC) |
| 分支 | `codex/unknown-system-error-next-stage` |
| 固定审查 commit | `8df203621854cfd50a8b44ee6fa7560299cd320b` |
| 研究总纲 blob | `e637e3769bde7814298ff012d0f42301884e2985` |
本请求文件在后续提交中新增；所有科研结论与证据均以以上固定 commit 为准。不要将之后的 HEAD 与固定快照混用。

> **请首先读取固定 commit 中的 `docs/research/RESEARCH_MASTER_PLAN.md`，完整理解 PGRCC 的研究主题、总体研究目标、核心科学问题、研究内容、总体研究思路和长期技术路线。然后结合这些内容审查本阶段实验、代码、数据和结论。不能只评价阶段任务是否完成，还要判断本阶段是否推动了总体 GMTI 研究目标，以及现阶段研究方向是否仍合理。**

## 必读材料

请按以下顺序读取固定 commit 中的材料：

1. [研究总纲](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/RESEARCH_MASTER_PLAN.md)
2. [动态研究状态](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/RESEARCH_STATUS.md)
3. [研究决策日志](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/RESEARCH_DECISION_LOG.md)
4. [ChatGPT 独立审查协议](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/CHATGPT_REVIEW_PROTOCOL.md) 和 [AGENTS.md](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/AGENTS.md)
5. [Phase R 导航](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/README.md) 与 [R22 导航](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/README.md)
6. [Phase I 结果报告59](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/59_v4_phase_i_240_case_results_20261204.md)
7. [冻结设计](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/config/r22_v4_causal_output_complete_confirmatory_draft_20261113.json)、[方法配置](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/config/r22_method_config_v2_range_roi.json)、[场景模板](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/simulator/scenarios/beam50_one_targets_continuous.run.json)、[seed registry](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/evidence/v4_phase_h/seed_registry_20261126.json)、[240-case registry](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/evidence/v4_phase_i/confirmatory_case_registry_streaming_resume_20261203_attempt003.json) 和本批次[授权记录](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/evidence/v4_phase_i/confirmatory_authorization_phase_i_streaming_resume_attempt003.json)
8. [完整矩阵执行审计](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/evidence/v4_phase_i/phase_i_final_execution_audit_20261204.json)、[统计结果 JSON](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/evidence/v4_phase_i/analysis_final/r22_v4_confirmatory_analysis.json)、[seed 级主终点 CSV](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/evidence/v4_phase_i/analysis_final/r22_v4_seed_level_primary.csv) 和 [H0 seed 级 CSV](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/docs/research/phase_r/R22/evidence/v4_phase_i/analysis_final/r22_v4_h0_seed_results.csv)
9. [冻结分析器](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/scripts/phase_r/analyze_r22_v4_confirmatory_matrix.py)、[执行器](https://github.com/shy-sgsg/PGRCC/blob/8df203621854cfd50a8b44ee6fa7560299cd320b/scripts/phase_r/r22_v4_confirmatory_executor.py) 及对应回归测试。

如果无法读取完整研究总纲或某项关键材料，请明确列出文件并将总体方向判断标记为 `NOT_VERIFIED`。不要用本提示词中的摘要代替实际阅读。

## 实验身份与结果摘要

- 冻结设计 SHA-256：`5f3cfa00f0409ea0129fea24b799bab8b6648cad2790d3accfe0c9399fb68455`；冻结 registry SHA-256：`aec071c3ad592d5c1825cad086c94ad71d20c70578b43107443c963545448d02`。
- Native CUDA 矩阵：180个 target-present case（30 seeds × 3速度 × 2时延）和60个独立 H0 case（30 seeds × 2时延），共240/240 `EVALUATED`。Stage2 面积地杂波 gate 为240/240通过，每例记录1,300个连续面积杂波 packets、6,508,782个 samples。
- 主要对比为 `M1_CAUSAL_PREFIX − Fixed D3`，负值有利于 M1。位置差 **−18.737963 m**，95% seed-cluster studentized bootstrap-t CI **[−20.343832, −17.245204] m**；通过批准的3 m MDE门。检测覆盖差 **−0.322222 pp**，95% paired-t CI **[−0.520332, −0.124112] pp**；通过−1.0 pp非劣门。每速度最低共同成功支持数为103、120、114，均不低于10。
- 独立 H0 的六个方法/条件中，假 Detection seed 事件和假确认航迹 seed 事件均为30/30；两项单侧 exact 95% 上界均1.000，冻结的严格 `<10%` 门全部失败。该结果不是全系统 Pfa 估计；A0/0 ns 同样失败，因此不能把问题直接归因于+4 ns误差。
- 目标存在条件的筛选门通过，不等于综合 GMTI 工作点通过。总体 `PERFORMANCE_VERIFIED=false`，AI 进入门仍为 `FAIL`。

## 关键证据边界

1. **完整归档未上传 GitHub。** 240份 compact archives 与 receipts 保存在本机输出目录；固定 commit 提供了逐 case 身份/哈希与最终执行审计、统计 CSV/JSON，但没有原始 IQ 或 ZIP 成员。因此你可以审查报告、代码和已提交聚合证据，不能声称独立解压、重算归档 CRC/SHA 或复跑 Native CUDA。对需要归档成员支持的判断标记 `NOT_VERIFIED`。
2. **执行源码跨多个 commit。** 运行 commit 分布为 `f7f189171f5ab1aaeecc010bf565c4aef75a60c1` 100例、`72291e38bdea795b940f4a14c633d5b15c2a484a` 139例、`f94dc43038763809413c25c885be0a99146fd9f8` 1例。239例17项 per-case source hashes 与 registry 匹配；唯一差异为 H0 seed1936001、0 ns 的 `r22_compact_archive.py`。另有3个编排源码没有逐 case 写入 source map。请评价这是否影响对应结论，不要笼统称240例由同一源码 commit 执行。
3. Stage2 与 Production binary SHA 在240例中一致；这支持运行二进制身份一致，但不替代对本机原始输入/归档的独立访问。
4. H0 每个seed包含10个有效beam-50周期；CUT统计空间相关，hit fraction仅描述性，不能替代 false Detection 或 false confirmed-track seed 事件端点。

## 请完成双层审查

### 第一层：阶段任务正确性

请核查：

- 统计分析是否按冻结 Scheme A、3 m MDE、每速度共同支持≥10、检测非劣界−1 pp、seed-cluster bootstrap-t及paired-t规则正确执行；独立统计单位是否始终为seed。
- H0两项事件定义、分母、exact上界及严格门限是否与批准合同一致；30/30事件是否被准确解释。
- 报告中的结果能否由已提交CSV/JSON相互核对；如无法从归档成员复核，请逐项标记范围。
- 240-case 完成状态、面积地杂波证据、三段源码commit身份、单文件哈希差异和三个未逐case记录的编排文件是否被完整、准确呈现。
- 失败门、缺失值、检测覆盖和位置共同成功口径是否可能对某方法有利；有无把描述性CUT比例误称Pfa，或把局部筛选门误说成整体性能通过。

### 第二层：总体研究价值与方向

结合研究总纲独立判断：

1. 这批数据实际回答了哪个科学问题，哪些问题没有被回答？特别检查它是否足以证明未知通道误差降低了总体 GMTI 性能，或只比较了估计方法与 Fixed D3。
2. M1的位置收益在检测非劣门通过、但所有H0事件门失败的条件下，具有怎样的研究价值和解释边界？
3. A0/0 ns也出现普遍H0事件，是否使下一步优先审查 Detection→cluster→TrackManager 假警链比立即改进通道误差估计更合理？这是否仍只是方向建议，而非已证实根因？
4. 是否有证据改变研究总纲的总体目标或长期技术路线？是否应调整低速目标保护、复杂杂波建模或未知系统状态估计的优先级？请指出证据和反证。
5. 是否满足AI进入条件？明确区分“发现任务缺口”“传统方法不能解决”和“AI有额外必要性”三个层次。
6. 给出一个最有价值的下一步建议及其最小验证范围、成功标准和停止条件；不要自动启动实验。

## 回答格式

1. 首先列出你实际读取的固定commit与文件；无法访问的材料单独列出。
2. 给出阶段裁决，并分别评价 `IMPLEMENTED`、`EXECUTED`、`EVALUABLE`、`PERFORMANCE_VERIFIED`。
3. 用表格列出主要统计结果、冻结门、审查判定和无法独立核验的边界。
4. 给出总体科研价值、当前方向裁决（`CONTINUE / STOP / PIVOT`）与 AI 进入裁决，并说明证据。
5. 提供一个下一步任务建议。不要修改文件、运行 CUDA、启动 AI 训练或把建议当作用户授权。
6. 如建议修改研究总纲，只提出具体文本/范围建议、依据和影响；必须等待用户明确批准，不能直接修改。
