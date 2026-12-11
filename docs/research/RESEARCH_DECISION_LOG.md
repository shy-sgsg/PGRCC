# PGRCC 研究决策日志

## 2026-11-28｜R22-V4 Phase H：冻结准备与逐 case 资源闭环完成，正式矩阵待单独授权

- **记录编号与身份：** `D-2026-11-28-R22-V4-PHASE-H-FREEZE-READINESS`；执行基线`4eb79daebe890895cf3aa2093edc2e53e88f68de`；分支`codex/unknown-system-error-next-stage`；研究总纲blob`e637e3769bde7814298ff012d0f42301884e2985`保持不变。冻结设计SHA-256为`5f3cfa00f0409ea0129fea24b799bab8b6648cad2790d3accfe0c9399fb68455`；最终CPU dry-run registry SHA-256为`1546ed2c90836c6cf163547080352f1bd16b93c18c1e28f0ff6011f7347cd57c`。
- **参数与seed裁决：** 按用户批准参数包冻结Scheme A、3 m位置MDE、每速度共同成功支持≥10、检测覆盖非劣界1个百分点、航迹覆盖描述性报告、target-present/H0各30 seed、seed-cluster studentized bootstrap-t、paired-t和两个H0单侧exact 95%上界严格低于10%的门。Seed registry哈希为`ec73bb776882a25cde4250d0092fec24157b7d38aaea6961729a909f1826abfd`；只声明已访问本地记录范围内无冲突，不声称外部全局唯一。
- **实际完成：** 三类此前缺失schema size pilot已执行；执行器改为逐case完整分片归档、校验后compact、gzip-9完整archive-set回执及可恢复检查点；只有回执与compact身份和CRC通过后才清理raw。新增每case文件系统峰值门与按PGRCC根目录allocated inode预测的20,000,000,000-byte最终保留门。最终CPU干跑生成240 case/120 batch及完整运行源码身份，状态`NOT_AUTHORIZED`，没有开始确认矩阵、Stage2、Production或AI。资源证据对target-present +4 ns使用P0清单构造的回执大小保守模型，明确不是实测。
- **存储清理：** 前三份旧CPU-only dry-run与复审前冻结预检共四份已由最新预检替代；新增旧预检逐文件大小/SHA复核后删除，释放2,330,624 allocated bytes，逐文件明细见[复审版清理台账](phase_r/R22/evidence/storage_reclaim_20261128/executor_reviewed_dryrun_cleanup_ledger_20261128.json)。前三份清理释放allocated bytes上界6,975,488。三份审计库存先做gzip-9往返字节核验后压缩替换，释放11,386,880 allocated bytes。唯一P0完整ZIP、pilot compact/receipt、真值和失败案例证据保留。详细数值见[Phase H报告57](phase_r/R22/57_v4_phase_h_size_pilots_and_matrix_freeze_20261128.md)、[最终干跑](phase_r/R22/evidence/v4_phase_h/preflight_20261128_executor_reviewed/confirmatory_dry_run.json)、[资源预算](phase_r/R22/evidence/v4_phase_h/resource_budget_20261128.json)和[清理台账](phase_r/R22/evidence/storage_reclaim_20261128/superseded_dryrun_cleanup_ledger_20261128.json)。
- **阶段与授权：** V4筛选设计`FROZEN`；三类pilot已执行但H0为`EVALUABLE_WITH_GAPS`，不作性能结论；正式矩阵`NOT_AUTHORIZED`、`PERFORMANCE_VERIFIED=false`，AI entry gate仍`FAIL`。冻结不构成执行授权。须先提交设计身份、240-case规模、约61.76小时调度估算、峰值磁盘与最终保留方案、断点续跑和剩余科研风险，再由用户一次性明确授权矩阵。

> 本日志只追加，不回写旧决定。以下条目根据各阶段原报告整理；它们记录“当时依据当时证据作出的决定”，不是补造新实验。长期研究主题、目标和技术路线以 [RESEARCH_MASTER_PLAN.md](RESEARCH_MASTER_PLAN.md) 为准；当前阶段与短期任务以 [RESEARCH_STATUS.md](RESEARCH_STATUS.md) 为准。本日志记录已作出的方向决定，不自动授权修改总纲，也不能单方面覆盖总纲中的长期目标。历史条目中的“总纲变更”描述其记录时的历史事件，不构成未来修改授权，且本次未改写这些结论。任何总纲正文修改（包括阶段状态、当前任务、下一步、标题、链接和文字整理）都必须在编辑前获得用户对具体内容或明确范围的批准。每次新增方向决定，须记录决策编号、日期、代码/证据身份、原假设、问题、关键发现、`CONTINUE / STOP / PIVOT`、对总体目标与研究计划的影响、是否建议更新总纲、停止条件和下一项优先工作。新决定可以取代当前方向，但不删除旧条目。

## 2026-11-26｜R22-V4 Phase H Task 1：统计契约修正，方向与执行仍待用户

- **记录编号与基线：** `D-2026-11-26-R22-V4-PHASE-H-TASK-1`；工作分支 `codex/unknown-system-error-next-stage`；起始快照 `9dc00d55808bbaac655de4a74344d0c8c1582e83`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 保持不变。
- **统计修正：** H0 主端点从周期比例统一为“独立 seed 的十个有效 beam-50 周期中至少一次 false Detection”；周期事件比例、unique track/seed、false CUT fraction分别为辅助或描述统计。缺失 TrackManager 数据不再视为零航迹；不完整周期不记零事件。执行器校验、默认拒绝授权模板和分析输出均通过同一端点常量绑定。
- **覆盖区间适用性：** 六个 synthetic 场景、三个候选方法、每场景1,500个数据集的 CPU 模拟没有 GMTI 含义。paired t 的边界错误非劣通过率点估计2.93%（MCSE 0.44 pp），percentile为3.20%（0.45 pp），两者差异小于模拟误差；BCa为4.40%（0.53 pp）。paired t 仅作为待批准候选，全相同 seed 差值保持不可评估。
- **分析链路：** 新增冻结 registry/已验证归档的 CPU 离线分析入口。完整synthetic fixture的归档分析链路完成；缺失机会、真值状态、错配seed及非法matched字段均保持不可评价或被拒绝。真实确认性 registry/归档不存在于已授权执行中，因此未作真实矩阵分析或性能结论。
- **阶段状态：** Task 1 代码与 CPU 验证完成；统计方向准备`READY_FOR_USER_DECISION`，但 V4 仍`DRAFT_NOT_FROZEN`、`CONFIRMATORY_EXECUTION=NOT_AUTHORIZED`、`PERFORMANCE_VERIFIED=false`、`AI_ENTRY_GATE=FAIL`。没有运行 Stage2/CUDA/Production/AI，没有删除或迁移历史数据。
- **待用户决定：** Scheme A、MDE 3 m、两类各30个独立 seed、每速度共同支持10、检测覆盖非劣1.0 pp、航迹覆盖描述性、两项 H0 上界各严格低于10%、位置 bootstrap-t 10,000次 PCG64 seed22029，以及 paired-t 覆盖区间候选；另询问外部seed registry、必要 size pilot授权及唯一 P0 ZIP 的独立迁移路径。上述均未批准。
- **记录入口：** [Phase H Task 1 报告](phase_r/R22/54_v4_phase_h_final_contract_and_freeze.md)、[区间适用性机器结果](phase_r/R22/evidence/v4_confirmatory_contract/coverage_interval_suitability.json)和[CPU链路验证摘要](phase_r/R22/evidence/v4_phase_h/task1_cpu_validation.json)。

## 2026-11-24｜R22-V4 Phase G：统计契约闭合，冻结决策待用户

- **决策编号与审查身份：** `D-2026-11-24-R22-V4-PHASE-G-STATISTICAL-CLOSURE`。Phase F 基线 commit `ddbf057d8d944c54f94af54e239cc00644988f1a`；Phase G 固定审查快照 commit `2355118855fc4dfc61aa290c1f7f707d51216981`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。后续仅把该完整身份写入审查入口，不改变快照内容。
- **发现与修订：** bootstrap-t 区间反演公式原实现正确，但说明将95%双侧区间上端点误写为使用97.5%学生化统计量分位数；现纠正为 `U=mean−q_0.025(T*)×SE` 并增加公式测试。全相同 seed、零标准误重抽样和非有限统计量改为 `NOT_EVALUABLE`，不报告退化零宽区间。位置共同成功支持下限变成显式冻结字段；未批准时仅保留描述量并排除正式推断。H0增加 false-confirmed-track-event 的 seed级事件率和 exact 单侧上界，并保留唯一track count/seed辅助统计。
- **支持下限审计：** V3.3历史 SNR20/+4 ns、12个seed×3个速度、M1 batch与Fixed D3配对中，每个seed-speed计划200个机会，共同成功数117–161；候选下限1/5/10均36/36通过。该历史batch数据无法区分下限，且不是V4因果前缀结果，故没有选定门槛。
- **远端与资源：** 只读 GitHub 查询得到目标分支`ddbf057d8d944c54f94af54e239cc00644988f1a`、master `39d4165df96eea6c2c090d7d9bf054c637c7b6a1`，与本地origin refs一致。复用既有 project-scope扫描125个身份manifest、418个ZIP、421个嵌入manifest，未见候选 seed 冲突；外部离线registry、GitHub artifacts/LFS 未验证。项目根实测18,707,902,464 bytes allocated，低于20,000,000,000-byte最终上限；唯一13,037,254,578-byte P0 ZIP及17,603,158-byte compact留在本机。四类schema尺寸只测得 target-present +4 ns，峰值临时空间未知。本阶段未移动、删除、上传P0或使用Google Drive。
- **阶段证据状态：** 定向统计测试34 passed、执行器测试15 passed；真实 Stage2、Native CUDA、Production、确认矩阵和AI均未执行。`IMPLEMENTED=true`、`CPU_TESTED=true`、`NEW_GMTI_EXPERIMENT_EXECUTED=false`、`EVALUABLE=false`、`PERFORMANCE_VERIFIED=false`。设计 `DRAFT_NOT_FROZEN`、确认矩阵 `NOT_AUTHORIZED`、`AI_ENTRY_GATE=FAIL`。
- **方向决定：** 长期研究方向 `CONTINUE` 于总纲规定的 GMTI 研究和基于任务的传统方法能力边界；Phase G 本身只完成确认性统计准备，不证明未知误差估计器有性能优势。没有证据转向低速目标、复杂杂波或AI。
- **待用户决定与下一步：** 位置方案A/B、工程MDE、每速度共同支持下限、检测覆盖非劣margin、航迹保护是否为硬门、两项H0上界和seed数仍为空。另需四种schema和峰值临时空间测量，以及用户提供的外部seed registry（如存在）。先完成固定快照 ChatGPT 双层审查；其后再由用户决定是否授权size pilot及确认性CUDA矩阵。不得把此前单case P0授权解释为矩阵授权。
- **记录与证据：** [统计闭合报告](phase_r/R22/52_v4_phase_g_statistical_contract_closure_20261124.md)、[方向/决策报告](phase_r/R22/53_v4_phase_g_research_direction_and_final_decision_20261124.md)、[机器证据](phase_r/R22/evidence/v4_phase_g/README.md)、[固定快照ChatGPT审查请求](phase_r/R22/CHATGPT_REVIEW_REQUEST_V4_PHASE_G_FINAL_DECISION.md)。

## 2026-11-24｜R22-V4 Phase F：冻结决策准备完成，矩阵保持未授权

- **决策编号与身份：** `D-2026-11-24-R22-V4-FINAL-FREEZE-READINESS`。分支 `codex/unknown-system-error-next-stage`；实施基线 HEAD `a81bdce906037d6a68c5e15cfe2d1578c8baedf4`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **统计修正：** 将“改善大于0、点估计达到MDE”（方案A）和“统计证明改善超过MDE”（方案B）分开。正式候选是两侧95% seed-cluster studentized bootstrap-t；使用5,000个合成seed数据集/场景及1,000次内层重抽样校验代表性边界。方案A真实改善恰3 m、MDE 3 m、覆盖差0且NI margin 0.5 pp时位置/覆盖联合通过约50.64%；方案B真实改善6 m对MDE 3 m时联合通过约91.00%。这些为基于历史V3.3方差的统计模型模拟，不是V4实测性能。27,000行参数网格使用t-reference规划，非精确bootstrap功效。
- **机会与H0：** 共同成功为空的seed位置主终点标为不可评价并使总体定位主张inconclusive，不删除seed、不替换、不把miss填零；算法miss/fallback仍留在检测覆盖分母。H0区分seed-any-event、seed内period-event fraction及按唯一confirmed track ID计的错误航迹。30个H0 seed零事件的单侧95%上界仍为9.503%，只支持beam50/十周期任务口径，不代表全机系统Pfa。
- **compact与空间：** 本机生成17,603,158-byte compact（SHA-256 `71b50b6110e04403b2152f8e292bb3e7df9ae4201fd2790d9d97595e7b12ae5a`），430/430成员SHA及ZIP CRC通过，11张核心表独立复算逐字节一致，重分析未读取完整P0 ZIP。原始13,037,254,578-byte P0 ZIP（SHA-256 `0974e1dfd1467cdd2bdced856e8c673d40c8966a53ab05261d0c5db2d99c4b02`）保留且未修改。移除两份确认重复的旧compact，净释放35,206,116 bytes。项目根目录实测18,379,873,713 bytes，低于20,000,000,000-byte最终限额；未来矩阵输出预测会超限，需要在结果汇总/审查后按授权清理。
- **执行器与测试：** CPU dry-run为240 cases/120 batches、1,470科学槽位、2,520 Production调用、1,200–1,440 Stage2调用；状态`NOT_AUTHORIZED`，Stage2/Production/CUDA/AI均未启动。21个R12/R21/R22测试文件254 passed、0 failed。四类case schema只由synthetic CPU fixture验证；125份本地身份manifest和418个本地ZIP中421份身份manifest未见候选seed已执行冲突，但外部/远端归档未审计；四schema真实完整输出资源测量也缺失。
- **阶段裁决与方向：** `READY_FOR_USER_FREEZE_DECISION`（供用户选择阈值和统计主张），正式设计仍`DRAFT_NOT_FROZEN`、矩阵执行门`BLOCKED`。长期研究方向`CONTINUE`，限总纲既定GMTI物理与任务研究；低速/复杂杂波未因此升级主线；`AI_ENTRY_GATE=FAIL`。定位MDE、检测覆盖非劣margin、航迹界值、H0接受边界、seed数量均未获批。没有修改研究总纲、算法或实验参数。
- **后续唯一事项：** 用户/工程需求方先选方案A/B及工程界值；随后完成远端/外部seed registry复核，必要尺寸pilot另行申请授权，正式矩阵仍需单独授权。报告和机器证据见[R22-V4 Phase F导航](phase_r/R22/README.md)、[统计修正](phase_r/R22/47_v4_statistical_hypothesis_and_power_correction.md)、[compact验证](phase_r/R22/48_v4_compact_archive_validation.md)、[执行器闭合](phase_r/R22/49_v4_confirmatory_execution_runner_closure.md)、[冻结选项](phase_r/R22/50_v4_confirmatory_final_freeze_options.md)、[科研裁决](phase_r/R22/51_v4_scientific_direction_and_next_stage_decision.md)及[固定快照ChatGPT审查请求](phase_r/R22/CHATGPT_REVIEW_REQUEST_V4_FINAL_FREEZE_READINESS.md)。

## 2026-11-23｜R22-V4：CPU 集成闭合；pilot 受当前临时空间下界阻止

- **决策编号与身份：** `D-2026-11-23-R22-V4-CPU-INTEGRATION-CLOSURE`。分支 `codex/unknown-system-error-next-stage`；代码基线 `ce7d1a96b6902b02b94408e5b2fabf02c275955b`；本次交付 commit 见报告与审查入口；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 保持不变。
- **问题与证据：** V4 草案需要 runner 实际方法子集与静态登记一致，并保证真值身份、完整输出归档及 raw 清理可以审计和断点续跑。本次扩展源感知执行计划、分支身份和真值映射检查、V4 完整归档与 cleanup ledger。CPU 集成回归110项通过；静态计划为240 cases、1,470注册槽位、1,260注册 Production 槽位、2,520个总 Production 调用及1,200–1,440个Stage2调用。静态计数不代表执行结果。
- **资源与执行：** 当时卷可用空间约8.38 GiB；单个+4 ns case仅raw及校正输入的协议推导下界约8.856 GB（8.25 GiB），名义剩余约0.13 GiB，不含CSI/Production输出、归档峰值和运行余量。未运行 Stage2、Native CUDA Production、pilot或确认矩阵。只清理本次CPU测试生成的 `/tmp/pgrcc-r22-v4-*` 临时夹具，未清理历史数据、失败现场或仓库未跟踪材料。
- **阶段裁决：** `CPU_INTEGRATION_PASSED / V4_DRAFT_NOT_FROZEN`。`IMPLEMENTED=true`、`CPU_INTEGRATION_TESTED=true`；真实实验`EXECUTED=false`、`EVALUABLE=false`、`PERFORMANCE_VERIFIED=false`。本阶段只支撑研究评价基础的工程可靠性，不提供未知误差任务收益、Known recovery、盲估计差距或AI必要性证据。
- **下一步与停止门：** 先独立审查本次固定交付快照；只有统计界值、seed身份审计和足够的临时磁盘空间均闭合、且用户另行授权后，才可开展单case尺寸pilot。尺寸pilot不可替代确认矩阵。无新证据支持修改总纲、训练AI或开发Router。
- **详细证据：** [集成闭合报告](phase_r/R22/33_v4_integration_closure_20261123.md)、[CPU验证](phase_r/R22/34_v4_cpu_integration_validation_20261123.md)、[磁盘 readiness](phase_r/R22/35_v4_cuda_pilot_readiness_20261123.md)、[机器证据包](phase_r/R22/evidence/v4_integration_closure_20261123/README.md)。

## 2026-11-22｜R22-V4：工程实现闭合，实验与冻结门仍未通过

- **决策编号与身份：** `D-2026-11-22-R22-V4-PREFREEZE-IMPLEMENTATION`。分支 `codex/unknown-system-error-next-stage`；工程源码提交 `bbb609cc31c659c5cb7963519784a2d856b701db`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **问题与处理：** 将批量 M1/Huber 对照改为只使用周期 `0…k` 的因果前缀并在当前周期应用校正；增加每个 target/period/method/role 的固定 truth-centered `CSI_AFTER` 逐格复数记录；增加专用完整输出归档、续跑时的归档 SHA/manifest SHA/member inventory/ZIP CRC 校验及 CUDA driver identity 记录。
- **验证与证据边界：** 定向回归 67/67 通过，Python 语法编译和 `git diff --check` 通过。实际 Stage2、Native CUDA、Production、目标任务或完整矩阵均未运行。测试夹具证明的是代码和门控路径；不构成物理闭合、估计性能或检测性能证据。`IMPLEMENTED=true`，测试路径 `EXECUTED=true`，真实实验 `EXECUTED=false`，实际数据 `EVALUABLE=false`，`PERFORMANCE_VERIFIED=false`。
- **阶段裁决：** `CONTINUE` 仅限冻结前独立代码审查、统计界值决策和 seed/输入身份审计；V4 仍 `DRAFT_NOT_FROZEN`。MDE、检测覆盖率非劣界值、独立审查、seed 注册审计及授权后的代表性尺寸 pilot 未闭合。不得从本提交推断 CUDA pilot 已完成或确认实验获批。
- **磁盘与保留：** 清理仅限测试生成的约7.7 MiB Python/pytest caches；保留所有现有 `.scratch`、实验原始数据、compact 归档、历史结果和失败证据。工作树约4.8 GiB、项目约5.3 GiB，均低于最终20 GiB上限。
- **总纲与后续：** 不建议基于工程实现改写长期研究方向；总纲正文保持原样。当前契约、冻结前闭合报告与 ChatGPT 审查请求见[R22导航](phase_r/R22/README.md)。

## 2026-11-06｜R22 V3.1：资源/身份门控早停；完整 Screening 未完成

- **决策编号与身份：** `D-2026-11-06-R22-V3.1-UNKNOWN-STOP`。分支 `codex/unknown-system-error-next-stage`；实验源码 commit `a2d8e65514847e4cc97e9e78df0c5cbafe528217`；Production binary SHA-256 `d9e4d2e0b8429c5415e94be1af0230f3c0148455c394dc6d661e7e6c13a4ad1e`；总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **原计划与执行：** V3.1 计划288个 case / 4,320个适用 ON method×mode 单元。Native CUDA实际尝试6个 case：5个通过，seed1932001、0.5 m/s、30 dB、+4 ns case `UNKNOWN_STOP`；该失败 case 15/18单元可评价、3单元未知，282个 case和4,230个方法单元未执行。6个 case全部来自1个 seed，不能支持统计性能结论。
- **物理和失败事实：** 6个 case 的连续面积杂波 gate 均通过，每 case 1,300 packets / 6,508,782 samples。失败 case 的50份 branch manifest中47份通过、3份 return code=1；C2 Mode-B ON 日志直接记录 CUDA memory allocation OOM；C2 Mode-A TO 与 C3 Mode-A OFF 的根因 `NOT_VERIFIED`。不能把资源错误改称算法性能失败。
- **身份审计：** matrix manifest 设计 SHA `696dce5b18fab9209f57c7d49922ff3c1ae4ea52f0a524c34cede8e8b933e635` 与仓库冻结 V3.1 JSON SHA `26e202fca197ae1f62cfad099cdf895de7b834eed1622c553e80b8cd2b94a839` 不一致；未找到 manifest hash 对应文件。因此精确实验设计身份未闭合，6-case运行与已提交冻结设计的逐字节绑定 `NOT_VERIFIED`。保留原 manifest，不追溯修改。
- **可评价性与方向：** V3.1 `UNKNOWN_STOP / INCOMPLETE`；不排名、不报告 Pd/Pfa 或算法增益；`PERFORMANCE_VERIFIED=false`、`AI_ENTRY_GATE=FAIL`。总体 GMTI研究方向没有新证据要求改变；不修改研究总纲。
- **磁盘与保留：** 六个compact ZIP CRC均通过、合计29,776,837 bytes；ledger累计移除8,826个文件、47,246,962,032 logical bytes，raw文件为0。44.0 GiB仅为 ledger逻辑大小之和，不等于实际物理释放量。项目树约3.4 GiB，低于20 GiB最终上限；失败compact ZIP已纳入Git审查包，成功case归档仍在本机输出根。
- **停止条件与下一步：** V3.1终态不续跑、不重试失败分支、不降低门槛或缩小288-case范围。若恢复完整筛选，必须创建独立新版本与输出根，先闭合实际design path/SHA并记录显存用量；设备资源满足 Production 分配需求后才从队列起点启动完整范围。任何资源失败仍按新版本契约停止。详情见[V3.1早停审计](phase_r/R22/24_v3_1_screening_early_stop_20261106.md)、[compact证据摘要](phase_r/R22/evidence/v3_1_early_stop_20261106/case_summary.json)和[失败归档](phase_r/R22/evidence/v3_1_early_stop_20261106/failure_case.zip)。

## 2026-11-06｜R22 V3：保留 UNKNOWN_STOP；通过独立 V3.1 全量重跑继续

- **决策编号与固定身份：** `D-2026-11-06-R22-V3-REPLAY`。V3 执行源码 commit `003366a7c04877d36281b268c83bfcb08bf7b810`；V3 design `R22_EXTENSION_20261105_V3_METHOD_LEVEL_CONTINUATION`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985`。
- **问题与 V3 停止结果：** 288-case Screening 运行了3个完整通过 case；第4个 case 的54个 Production branches中53个通过，`P2 / Mode-A / ON` 在第10周期 `raw_align` 失败，日志记录 beam quality gate `valid=0/1`。失败时空闲显存约 `0.056 GiB`，具体 CUDA error code未保存。按冻结规则，V3 matrix 保持终态 `UNKNOWN_STOP`，不以普通方法能力缺口继续，也不直接续跑。
- **后续诊断：** 同 seed1932001、0.5 m/s、20 dB、+4 ns、20目标、10周期、beam50 使用相同 Production binary做诊断重放。运行前 GPU 空闲1215 MiB、利用率94%、76°C；9/9 production branches通过，包含原失败分支。面积杂波门通过（1300 packets、6,508,782 samples），3条ON任务行可评价，1200个目标机会行，H0=0，实测Pfa不可评价，`PERFORMANCE_VERIFIED=false`。重放支持资源状态相关假设但未证明原失败根因，也不回写V3结果。
- **磁盘清理：** 该诊断生成的401个可再生 `.bin`、6,888,974,776 bytes，在清理前逐文件记入 SHA ledger 并移除；剩余 `.bin/.npy/.npz` 为0。保留约200 MiB的manifest、XML、日志、CSI/CFAR/task/truth和cleanup证据。项目 worktree约3.3 GiB，低于20 GiB最终上限。
- **方向判断：** `CONTINUE` 传统强 Baseline 能力边界与关键 GMTI任务指标评价；`AI_ENTRY_GATE=FAIL`。本证据不证明算法改进，不证明目标任务性能，不改变长期研究方向。研究总纲未修改。
- **下一项唯一任务：** V3.1 新设计、新matrix/raw/archive根，从队列起点执行全部288个 case和4,320个适用ON method×mode单元。V2/V3历史归档与这次诊断重放均不计入V3.1覆盖率。任何未知/shared/runtime gate失败仍按契约停机；不降低门槛或缩小矩阵。只有全量Screening汇总和方向评估完成后才裁决是否单独冻结Confirmatory，不自动启动AI、Dense或Router。
- **V3.1 design SHA-256：** `26e202fca197ae1f62cfad099cdf895de7b834eed1622c553e80b8cd2b94a839`。
- **证据：** [V3早停与重放审计](phase_r/R22/21_v3_screening_early_stop_20261106.md)、[V3.1契约](phase_r/R22/23_v3_1_post_replay_screening_contract_20261106.md)、[V3.1设计](phase_r/R22/config/r22_extension_experiment_design_v3_1_resource_replay_20261106.json)及本机诊断 manifest `outputs/r22_v3_diagnostics_20261106/p2_modea_on_case/attempt_001/r22_run_manifest.json`。

## 2026-10-22｜R3/R4：阶段状态 INCONCLUSIVE，AI 必要性未建立

- **当时问题：** 修复后的生产链中，未知通道误差是否造成任务损失，或零误差下低速/杂波是否已成为更重要瓶颈？
- **证据：** R3 在受控 C2 `+4 ns` 条件下，对 seed101/202/303 观察到若干任务参数误差的同向退化与 Known physical correction 恢复；R4 seed101 的低速 ROI、最终 CFAR unique-hit 聚合和部分方法评价未闭合。
- **判断：** 特定时延注入值得继续验证，但当时不能确定整个研究主线；低速和杂波候选也不能排序。AI 不具备必要性证据。
- **影响：** R3/R4 不构成低速或未知误差的论文级胜出结论；保留失败和 `NOT_EVALUABLE` 项，不降低门槛。详见 [R3/R4 方向决策](phase_r/07_research_direction_decision.md)、[R4 评价审计](phase_r/R4_CFAR_H0_audit.md)。
- **当前状态：** 作为历史阶段判断保留；后续 R8–R12 增加了特定时延场景证据，但仍未解决候选方向的公平 Baseline 排名。

## 2026-10-23｜R8/R9：继续确定性盲校正的有限任务评估

- **当时问题：** 修复 CFAR 后的 `+4 ns` 退化能否跨独立 seed 重现，Known correction 是否恢复任务表现，固定/盲 D3 与 Known 尚有多大差距？
- **证据：** R8 三 seed 的正确检测机会 A0/B/C 为 `8/9、0/9、8/9`，已知校正输入闭合；R9 的固定与在线 D3 在这组留出场景中恢复了部分检测计数，但估计精度、参数误差和任务指标仍未全面达到 Known。结果仍受场景、目标机会和统计限制约束。
- **判断：** 有理由继续做一次边界明确的确定性物理估计与误差传播审查；没有理由开始 AI 训练或把盲估计普遍化。
- **影响：** R10/R11 聚焦正确目标关联、相位到参数误差传播与模型边界；这是一段具体证据追踪，不把固定时延提升为长期课题目标。
- **来源：** [R8 方向裁决](phase_r/R8_research_direction_decision.md)、[R9 方向裁决](phase_r/R9_research_direction_decision.md)。

## 2026-10-24｜R11：当时建议一次物理匹配估计验证（后由 R12 取代）

- **当时问题：** 在冻结的同一目标任务门下，物理模型匹配的确定性时延估计能否改善相对固定 D3 的校正精度？
- **证据：** R11 单 seed、单 period 的固定目标 cell 扫描中，C2/F2 输入、CSI/CTDR 相位及测角定位随校正量接近已知 `4 ns` 而闭合；径向速度仍不可评估，且未证明 blind estimator 可达到 Known。
- **当时判断：** 只建议一个有限的物理匹配估计 pilot；不自动运行、扩 seed 或训练 AI。
- **当前状态：** 该建议已由 R12 执行并由下条决定替代。R11 的机制证据仍保留在其单场景范围内。
- **来源：** [R11 方向裁决](phase_r/R11_research_direction_decision.md)、[R11 后更新方向快照](phase_r/Phase_R_updated_research_direction_decision.md)。

## 2026-10-24｜R12：PIVOT 到公平 GMTI Baseline 评价

- **代码与数据身份：** R12 seed404 Native CUDA Production；一个 C2 `+4 ns` 条件、三个目标机会，15 条分支。详细输入、源码、配置和运行身份见 [R12 紧凑证据包](phase_r/evidence/r12_physics_matched_delay_20261024/README.md)。
- **研究问题：** 在已知校正上限、物理匹配 M1 与固定/同输入 D3 对照后，未知系统固定时延估计是否仍值得作为主要创新方向？
- **直接证据：** 未校正 B 为 `0/3` 正确检测，A0/Known 为 `2/3`；M1 与固定 D3 各为 `3/3`。M1 同输入时延误差约 `0.2406 ns`，D3 约 `0.4119 ns`，但 M1 的角度/位置与地速指标方向不一致，且 M1 F2 输入 RMS 残差仍约 `2.684%`，未达到 Known 闭合。单 seed 不支持统计性 Pd/Pfa 或可重复性能判断；CFAR unique-union hit-cell、经验 Pfa 和径向速度 RMSE 未评估。
- **判断：** `PIVOT`。固定静态时延估计停止作为博士论文主要创新方向，并保留为确定性 Baseline。当前转向其他 GMTI 瓶颈的公平 Baseline 评价；AI 必要性未建立；不预选低速目标或复杂杂波为胜出方向。
- **对路线的影响：** 后续不自动追加时延 seed/R13，不开始 AI 训练，不把低速/复杂杂波的潜在难点写成已证瓶颈。比较应先审计共享评价条件，并区分不同信息自由度。
- **当前唯一优先任务：** 冻结小规模传统 GMTI Baseline 比较的共享评价契约，先审计现有 CFAR unique-union false-hit/Pfa 与径向速度可评估性，再据此限定可公平比较的任务和场景。若 Pfa 仍不可评估，限制相关主张，不把它伪装成通过，也不阻塞其它有效指标支持的受控比较。
- **停止/重开条件：** 若后续公平比较显示固定时延校正对其他主要瓶颈的归因不可缺少，可重新提出时延方向；若某候选方向缺少有效任务分母、真实信息输入或可重复收益，则停止对该候选排名。AI 只有满足总纲第 4 模块的证据门后才另行评审。
- **来源：** [R12 最终方向裁决](phase_r/R12_final_research_direction_decision.md)、[R12 生产任务比较](phase_r/R12_production_task_comparison.md)、[R12 盲估计验证](phase_r/R12_blind_validation.md)。

## 2026-10-24｜历史决定结构化索引补充

> 本节为上方已记录决定补充稳定编号和标准字段，不替代、删改或重新解释上方的历史条目。详细证据与限定仍以各自阶段报告为准。

| 决策编号 | 对应条目 | 原假设与关键发现 | 方向裁决 | 对总体目标/研究计划的影响 | 是否需要修改总纲 | 停止条件与下一项优先任务 |
|---|---|---|---|---|---|---|
| `D-2026-10-22-R3R4` | R3/R4 | 原假设是未知误差可能造成任务损失，低速/杂波也可能是候选瓶颈；R3 有窄场景时延方向证据，R4 低速 ROI 与 CFAR unique-hit 聚合未闭合。 | `CONTINUE` 有界评价与证据核查；总体瓶颈判断仍 `INCONCLUSIVE`。 | 不改变总体目标，不将时延、低速或复杂杂波升为唯一主线。 | 当时无总纲；本次总纲只把该结果作为历史证据。 | 若目标、分母、物理输入或生产门不成立，停止性能排名；当时按 08 计划先修评价并重审现有 case，后续已由 R8–R12 新证据取代。 |
| `D-2026-10-23-R8R9` | R8/R9 | 原假设是时延损失可跨 seed 重现，确定性盲校正可能回收部分任务差距；R8 的 A0/B/C 检测机会为 `8/9、0/9、8/9`，R9 校正仍未全面达到 Known。 | `CONTINUE` 有界确定性估计与误差传播审查；不启动 AI。 | 只把固定时延当作待检的中期问题，支撑后续 R10/R11 局部归因，不锁定长期课题。 | 当时无总纲；本次总纲记录为已完成历史阶段。 | 若盲估计不闭合或正确关联任务没有改善，停止时延方法扩展；当时后续为 R10/R11 归因，已由 R12 取代。 |
| `D-2026-10-24-R11` | R11 | 原假设是物理模型匹配的确定性估计有机会改善相对固定 D3 的校正精度；R11 只支持单 seed/period 的时延—相位—角度/定位关系，径向速度不可评估。 | `CONTINUE` 一个受限 M1 pilot；不自动扩 seed 或训练 AI。 | 这是阶段性验证选择，不把时延估计升为总体科学目标。 | 当时无总纲；之后由 R12 实验结果和当前总纲吸收/取代该建议。 | 若 M1 不能闭合到 Known 或任务指标不一致，停止作为主创新的论证；当时唯一后续为 R12 pilot，现已执行完毕。 |
| `D-2026-10-24-R12` | R12 | 原假设是固定时延盲估计可能达到足够 Known-like 校正并支撑主要创新；实际单 seed 中 M1 比同输入 D3 更接近时延真值，但 F2 未闭合、参数指标不一致，且只有三个目标机会。 | `PIVOT` 到传统 GMTI Baseline 公平评价；固定时延仅保留为确定性 Baseline。 | 保持 GMTI 物理模型与任务性能的长期目标，改变中期优先方向；AI 必要性和低速/复杂杂波优先级均未建立。 | **是。** 本次总纲明确 PIVOT、阶段 A–E、评价门和唯一下一任务；不改变长期研究对象。 | 若唯一 hit-cell、Pfa 或径向速度门仍不可评估，收窄可作结论的任务，不伪报指标；当前优先任务是冻结小规模 Baseline 共享评价契约，再设计受控比较。 |
| `D-2026-10-25-R13` | R13 | 零时延 seed101 Production 比较中，正常速度 TO target retention 出现候选差异；C2/C3 使用 paired OFF 参考、C0 不用；低速样例无稳定方法差异，统计 Pfa/radial RMSE 未闭合。 | `CONTINUE` 一次有界独立 seed 复核；R13 pilot 完成并停止，不自动续跑。 | 继续用可信 Production Baseline 识别任务瓶颈；不提升未知误差、低速、复杂杂波或 AI 为已证主线。Known bound 仅是特定校正问题参考。 | **是。** 更新 AI 适用范围、Known correction 比较边界与当前唯一建议；长期 GMTI 目标不变。 | 新 seed 复核正常速度 C0/C2/C3 配对 OFF/ON/TO；C2/C3 作同信息类别主比较。差异不复现、只有中间量改善或任务代价不可接受则停止。 |

## 2026-10-25｜R13：完成最小传统 Baseline CUDA 比较，建议一次有界独立 seed 复核

- **代码与运行身份：** source commit `3289c13bab6457bd1b190e393ddb01d51e9448e5`；Native CUDA、`USE_COREX=OFF`；RTX 3050 Laptop GPU；两场景 seed101，各 3 period；24/24 Production branches 通过。紧凑证据包含 manifest、逐 branch runtime/config/log、CFAR geometry、CSI tap、final detection、TrackManager CSV 和机器汇总。
- **研究问题：** 在固定零时延 baseline 场景，Current CSI、SCC、Robust DDC 是否出现值得复核的任务差距；区分处理算法和 paired OFF 参考信息。
- **直接证据：** continuous-area clutter 由 A0_ON 生成 390 packets/1,952,655 samples、mean power 0.0223353；C+N OFF 每期 IQ hash 与实际 background 文件相同。72/72 final-union CFAR map 与 geometry/log/valid CUT 闭合；18 个 role/period 组的 F1/F2 power-map hashes 在 A0/C0/C2/C3 间完全一致。正常速度 TO 中 C0 correct detection 为 2/3、target-only CSI retention −18.18 dB；C2 为 3/3、−4.11 dB；C3 为 3/3、+3.25 dB。ON 三者均 3/3，错误输出计数高。C2/C3 消费 OFF 标定参考、C0 不消费；低速挑战场景 CSI/检测差异未出现。单 seed 的三个 period 不独立，统计 Pfa、radial RMSE 和性能验证均未完成。
- **判断：** `CONTINUE` 一个严格限定的新独立 seed 复核正常速度 target-preservation 候选。C2 对 C3 是同信息类别比较；C0 仅作生产 Current operational anchor。若任务收益不复现或只有中间 CSI 改善，停止该候选方向。阶段 R13 本身已完成，未自动运行后续实验。
- **对路线的影响：** R13 完成 R12 后的 Baseline 评价 pilot；不证明未知系统误差普遍导致损失，也不回答 Known correction 或 blind estimator 与 Known 的差距。未证明低速/复杂杂波为主线，未证明 AI 有必要。Known-error correction upper bound 只作为特定误差校正问题参考，普通 Baseline 比较不强制套用四条件。
- **停止/重开条件：** 新 seed 的 C2/C3 target preservation 若不复现、对检测/参数无任务收益，或输出代价不可接受，则 `STOP` 此候选，不扩完整矩阵。若复现，仍需先审查任务重要性和替代解释，再决定研究方向；不自动训练 AI。
- **来源：** [R13 评价契约](phase_r/R13_evaluation_contract.md)、[R13 结果](phase_r/R13_minimal_comparison_results.md)、[R13 方向评估](phase_r/R13_research_direction_assessment.md)、[R13 证据包](phase_r/evidence/r13_baseline_cuda_20261024/README.md)。

## 2026-10-25｜R14：继续有限的 SCC / Robust DDC 任务级复核

- **决策编号与身份：** `D-2026-10-25-R14`。seed505、6.7 m/s、30 dB、0 ns delay、3 periods；执行源码基线 `095221bbfa458fd5f65bc1d095401cd04445aa9f`，R14 单场景 evaluator 的 tracked dirty 改动已纳入阶段变更。Native CUDA、`USE_COREX=OFF`；12 个 A0/C0/C2/C3 × OFF/ON/TO branches 通过。清理后的机器证据见 [R14 紧凑证据包](phase_r/evidence/r14_scc_robust_ddc_seed505/README.md)。
- **研究问题：** seed101 的 Robust DDC 相对 SCC 的 target-only CSI retention 候选差异，是否能在独立 seed 上复现并影响最终检测/航迹任务？
- **直接证据：** seed505 Stage2 真实生成 390 continuous-area packets、1,952,655 samples，平均功率 0.0234967；paired OFF/ON 与 C2/C3 F1/F2 identities 闭合，12 branches 及 36 张 CFAR map audit 通过。C3−C2 TO retention 为 +7.175 dB；ON target detection 两者均 3/3，C3 的非目标 detection rows 少 289（29.3%），false confirmed current-frame associations 少 177（38.5%）。但共同 ON 机会地速 RMSE C2/C3 为 1.086/9.259 m/s（n=2），末期目标候选 track ID 从 C2 的 6 变为 C3 的 64。经验 Pfa 与径向速度均不可评估，OFF 统计是 reference-in-sample。R13 seed101 同方向 retention 和 ON non-target rows 差异复现；两个 seed 仍不支持统计显著性或总体性能 claim。
- **判断：** `CONTINUE`，只继续有界的 C2/C3 确定性任务权衡复核。C3 的 false-candidate reduction 值得验证；地速/track continuity 代价、相对 C0 Current 的输出水平及 paired OFF 的部署可得性尚未闭合，故不判定 C3 整体胜出。
- **对总体目标与研究计划的影响：** R14 delay=0 ns，不改变 Unknown System Error Characterization 长期主线，也不能回答未知失配是否损害 GMTI。继续传统方法审查，不训练 AI、不开发 Router；R14 阶段到此结束，建议不自动执行。
- **下一项优先工作：** 若用户后续启动，优先用预注册的有限独立 seed 集合核验 C2/C3 的 ON 非目标候选与 current-frame false associations，并把 target track identity continuity 和 ground-speed error 作为共同任务指标；评估前确认 target-free paired OFF 的现实来源。H0/CFAR 仍须显式区分 in-sample hit fraction 与真实 Pfa。
- **停止条件：** 若 C3 false-candidate/target-retention 差异不再复现，或其 tracking/速度代价持续抵消收益，则停止把 C3 排在 SCC 前；只有多 seed 任务证据和可部署配对 reference 均成立时，才重开广泛研究价值评估。此证据不足以启动 AI。
- **来源：** [R14 设计](phase_r/R14_experiment_design.md)、[结果](phase_r/R14_minimal_comparison_results.md)、[方向评估](phase_r/R14_research_direction_assessment.md)、[证据包](phase_r/evidence/r14_scc_robust_ddc_seed505/README.md)。


## 2026-10-25｜R15：STOP 将 seed505 track switch 作为 Robust DDC 创新依据

- **决策编号与身份：** `D-2026-10-25-R15`。基线 `2b1942453b002045aaba4c1e35a8b93e75d0c38b`；复用 R14 seed505、0 ns delay 的 Native CUDA Production 记录；R15 固定检测回放为 CPU TrackManager counterfactual，没有新跑 CUDA。源码身份、输入 SHA 和回放配置见 [R15 证据包](phase_r/evidence/r15_seed505_track_association/README.md)。
- **研究问题：** C2/C3 面对相同正确目标 Detection 时，为何末期使用不同 track，且 C3 地速 RMSE 增大？这是否证明 DDC 有独立任务瓶颈？
- **直接证据：** C2/C3 三期 truth-matched D0 坐标相同。R15 Greedy replay 逐条复现生产 Detection-to-track edges：C2 `990/990`、C3 `701/701`。p0/p1 非目标候选使 track 7/64 的空间历史不同；p2 D3 与 D0 竞争时 C2 track 7 先取 D3、track 6 取 D0，C3 track 6 取 D3、track 64 取 D0。`updateMotionHistoryFromEN` 使用保留测量历史计算地速。p2 目标地速误差 C2/C3 为 1.523/13.092 m/s。Hungarian 改变 582/990 与 483/701 条关联；C3 末期误差下降到 5.389 m/s，C2 则升到 6.138 m/s，仍有 ID 切换且方向不一致。C3 的 151,087 CFAR unique hits 经聚类输出 701 detections，C2 的 97,155 hits 输出 990；不能据此宣称 Pfa 下降。
- **OFF reference 与限制：** C2/C3 Mode-A OFF hashes 与 H0 背景逐期相同，属于 reference-in-sample；实机 paired OFF 来源未验证。C0 不需 OFF、C1 ordinary subtraction 已实现但尚未运行。一个 0 ns seed 的关联反事实不能证明跨场景性能或未知通道误差效应。
- **判断：** `STOP` 把此次 track switch 当作 Robust DDC 本身的独立创新依据。它是候选生成、既有 Greedy 关联与历史地速估计的常规处理链交互；Hungarian 不是本例的通用修复。保留更宽的杂波抑制—候选分布—航迹连续性关系为待证问题，不因单例启动算法创新。
- **对总体目标与研究计划的影响：** 研究总纲维持广义 GMTI 物理处理链与任务瓶颈识别；未知系统误差仍是候选模块之一，不再写成唯一长期主线。R14/R15 的零时延 evidence 不能支持或反驳未知误差方向。AI 必要性未建立。
- **下一项建议与停止条件：** 若后续启动最小 Production 对照，优先评估 C1 `Gamma=1` reference-free ordinary subtraction 的 OFF/ON/TO 三角色，与 seed505 已有 C0/C2/C3 结果并列看 target preservation、非目标 Detection、current-frame association 和地速；只作单 seed 可行性检查，不自动扩 seed或完整矩阵。真实 paired OFF 获取方案不清楚时，先设计测量，不把仿真 OFF 当作实机能力。
- **总纲变更：** 是。更新 R14/R15 当前状态、删除过期的 seed505 复核建议，并明确广义 GMTI 目标及待用户启动的 C1 最小候选。
- **来源：** [R15 航迹关联分析](phase_r/R15_track_association_divergence_analysis.md)、[R15 CFAR 传播分析](phase_r/R15_cfar_detection_track_propagation.md)、[R15 OFF reference 审查](phase_r/R15_off_reference_deployability_review.md)、[R15 阶段裁决](phase_r/R15_research_direction_assessment.md)。

## 2026-10-25｜R16：STOP 将固定 C1 Gamma=1 作为本场景可接受替代

- **决策编号与身份：** `D-2026-10-25-R16`。seed505、6.7 m/s、30 dB、zero-delay、3 periods；本机 Native CUDA、`USE_COREX=OFF`。执行前 commit `2d2992b8b1fe54d42789c7250917ebac3c658de3`，runner/evaluator 与两组测试在执行时为 dirty；其运行版本源码快照、SHA-256、Production binary identity、device 与 toolchain 见 [R16 证据包](phase_r/evidence/r16_c1_gamma1_seed505/README.md)。A0/C0/C1 × OFF/ON/TO 共 9 branches 均通过。
- **研究问题：** 不依赖额外 OFF reference 的普通固定复数相减 C1（`Gamma=1+j0`）在 Production GMTI 链路的任务边界如何？
- **直接证据：** Stage2 连续面积杂波注入 390 packets、1,952,655 samples，测量平均功率 0.0234967；逐角色 3 periods 的 input 与 F1/F2 tap identities 闭合。27 张 CFAR final-union map/geometry audit 通过，每图 527,280 valid CUT。C1 ON/TO 目标正确检测各 1/3，C0 各 3/3；C1 检测行更少，但该值不是 Pfa。C1 H0 cancellation 为 −2.453 dB（C0 +5.582 dB），TO CSI retention −18.223 dB（C0 −0.671 dB），evaluator SCNR proxy 65.013 dB（C0 86.962 dB）。经验 Pfa 与 radial velocity `NOT_EVALUABLE`，单 seed `PERFORMANCE_VERIFIED=false`。
- **可比性限制：** R14 与 R16 的九个 Stage2 period inputs 及 C0 的 CSI before/F1/F2/after hashes 匹配，但 Production binary SHA 不同，C0 的 final-union CFAR maps 9/9 不同。因此 R14 C2/C3 不用于给 R16 C1 排名；不在本阶段重跑 C2/C3。
- **判断：** `STOP` 把固定 Gamma=1 C1 当作该场景的可接受整体替代；保留其 reference-free 传统基线结果。C1 非目标 Detection 减少不能宣称 Pfa 改善。该 zero-delay 单 seed 不回答未知失配因果效应，不否定合理盲估计器，也不证明 AI、低速保护或复杂杂波方向有必要。
- **对总体目标与研究计划的影响：** 不改变长期 GMTI 研究主题与科学目标；R16 是零时延传统 baseline 边界数据，不构成 Unknown System Error 的 A/B/C 证据。没有自动启动新实验或 AI。
- **下一项建议与停止条件：** 当前阶段停止。若用户之后启动新的方法比较，先统一 Production executable/source 身份和可评价任务门，再决定是否开展同 binary 的有限对照；不可把历史不同 binary 结果并列排名。若经验 Pfa/目标分母或处理链身份未闭合，收窄对应主张并停止排名。
- **总纲变更：** 仅依本阶段授权更新第 9 节当前状态与建议；其它章节未改。
- **来源：** [R16 冻结设计](phase_r/R16_experiment_design.md)、[R16 结果](phase_r/R16_minimal_c1_results.md)、[R16 方向评估](phase_r/R16_research_direction_assessment.md)、[R16 证据包](phase_r/evidence/r16_c1_gamma1_seed505/README.md)。

## 2026-10-25｜R17：定位 R14 使用修复前 GO-CFAR executable，停止跨版本排名

- **审计身份：** 基于工作分支 `codex/unknown-system-error-next-stage`、起始 commit `5d6d237732871ea98d27398754d02f4454198bf9`。本阶段仅做离线 manifest/XML/源码/证据审计；未运行 CUDA、未修改算法或参数。
- **研究问题：** R14 与 R16 的同输入 C0 Production CFAR maps 为什么相差约两个数量级，最早可以把分歧定位到哪一级？
- **关键证据：** R14 Production binary `f65a8aa446754cc79b6417f9275b3a01e73eb85098c6a4f9eaea0cb999c38962` 与 R7 `pre_fix_experiment_manifest.json` 的旧版 executable SHA 完全相同。R7 已证明该旧版 GO-CFAR float32 prefix/integral subtraction 会形成负/零门限并制造额外 hit。修复提交 `04958a996f6a1449fa3d9f158a4765493c85038d` 早于 R14/R16 所声明的源码提交；R16 数值诊断则记录 GO 方向直接重算路径。Stage2 输入、F1/F2 taps、CSI 输出 real/imag hashes、CFAR XML 参数和 geometry 均匹配，R14/R16 C0 CFAR maps 9/9 不同。
- **结论与边界：** 已确认 R14 实际使用修复前 binary，足以解释它与 R16 修复后处理路径不可比。R14 专属 power/threshold maps 已清理，无法逐 CUT 计量 R14 的旧版门限错误数或将每个 hit 标为错误；R14 复用该 executable 的具体构建/缓存操作因旧 CMake cache、编译器和完整构建日志未留存而不可追溯。
- **研究裁决：** `STOP` 将 R14 与 R16 的跨 executable C2/C3/C1 结果并列排名，也停止把 R14/R15 的 track replay 当作修复后 Production 证据。保留各报告为其真实历史运行记录。R16 同 binary C0/C1 的冻结单 seed 比较不受该跨版本身份问题影响。
- **对总体方向的影响：** 改善 GMTI Production 结果的数值与可比性审计；不改变长期研究主题，不回答未知系统失配因果问题，不建立 AI 必要性，也不确认低速/复杂杂波主线。
- **下一项建议（未授权）：** 若用户继续 C0/C2/C3 比较，先用同一个修复后 Native CUDA executable 完成一个 seed505 OFF/ON/TO 有界复验，并保留实际 CFAR 输入、power、threshold、geometry 和 map 身份；不得自动运行。
- **总纲治理记录：** 本 R17 任务获得用户对总纲第 9 节原 R16 前三段的明确、有限恢复授权。现已恢复到 R16 前 blob `e637e3769bde7814298ff012d0f42301884e2985`，仅该范围有改动；R16 实验事实和报告未被回写。之后任何总纲正文改动仍须事先获得用户明确批准。
- **来源：** [R17 binary 身份审计](phase_r/R17_production_identity_audit.md)、[R17 CFAR 分歧分析](phase_r/R17_CFAR_divergence_analysis.md)、[R17 可比性契约](phase_r/R17_baseline_comparability_contract.md)、[R17 方向评估](phase_r/R17_research_direction_assessment.md)、[R7 数值根因](phase_r/R7_CUDA_CFAR_numerical_root_cause.md)、[R14 证据包](phase_r/evidence/r14_scc_robust_ddc_seed505/README.md)、[R16 证据包](phase_r/evidence/r16_c1_gamma1_seed505/README.md)。

## 2026-10-25｜R18：完成零时延传统 Production 矩阵；停止性能排名

- **决策编号与执行身份：** `D-2026-10-25-R18`。Native CUDA Release，`USE_COREX=OFF`；实验 runner 源码 commit `014352ace1c4ad0bade0d759a099a47fe9ecfaa9`，Release build 来源 commit `4c6d4d303621324f5e174db0ba1811c5691df2e2`；Production binary SHA `3328d7c61bc36b6d3b906692e355c46c328150c0399fa457e6f871bcb79abaf0`。R18 配置 SHA `3af60966332877095e5447247ab08cb39a54ef7a15681f37adf33cc251082ae1`。
- **研究问题与范围：** 在固定零通道误差的 area-clutter Production 场景中，核验 C0/C1/C2/C3 的处理和任务记录。12 场景为 seed 606/707/808 × 6.7/0.5 m/s × 30/20 dB，每场景 21 branches，共 252 个 Native CUDA Production branches。Mode-A 的 C2/C3 使用 paired-OFF 参考，Mode-B 使用 ON 可观测数据，分层报告。
- **直接证据：** 12/12 场景都实测生成 390 continuous-area packets、1,952,655 samples；测量面积杂波均功率 0.0227470–0.0232009。12/12 因果 triplet、valid-CUT geometry/分母和 final-union-hit 审计通过。每方法/速度/SNR 组合观察到 9/9 truth-period target matches；该计数是描述值，不是统计 Pd。
- **未闭合项：** 真实 empirical Pfa、PK/PKR residual closure、目标专属幅相/SCNR、径向速度误差及 ID-switch lineage 不可评估，因此 `PERFORMANCE_VERIFIED=false`。seed909 的 area 与预注册 Stage2 统计门通过，C2 support 一致；C3 的 117 个 group 有 116 个 support count 不匹配冻结的 exact-support 门。按预注册规则停止评价，没有放宽门槛，未得到独立任务性能差值。
- **裁决：** `INCONCLUSIVE`；完成阶段并停止本轮方法性能排名。零时延结果不能回答未知通道误差是否降低 GMTI、Known correction 恢复多少或盲估计距 Known 多远。当前证据不支持低速目标、复杂杂波或 AI 主线优先级变化。
- **对总体目标与总纲的影响：** 不改变研究主题或长期路线。Master Plan blob `e637e3769bde7814298ff012d0f42301884e2985` 完全不变。没有启动下一阶段、AI 训练或新实验。
- **后续建议与停止条件：** 若用户继续，先授权限界的现有证据/评价契约审查，确认 H0 false-CUT、PK/PKR residual 与目标/Detection/TrackManager lineage 的可补性；再决定是否设计单一非零物理误差的四条件因果试验。此建议不是启动授权。
- **清理：** 保留每场景的非数组审计、manifest、XML/log、CSI/CFAR/Detection/TrackManager 输出和 summary；删除可由 seed/config 重建的原始 arrays，详见 [R18 cleanup ledger](phase_r/R18/evidence/cleanup_ledger.md)。整个项目根目录当前约 2.8 GB，低于 20 GB。
- **来源：** [R18 结果](phase_r/R18/06_signal_and_task_results.md)、[方向裁决](phase_r/R18/09_next_research_direction.md)、[质量审计](phase_r/R18/05_execution_and_quality_audit.md)、[完整 evidence 导航](phase_r/README.md#r18-native-cuda-传统方法-production-矩阵-2026-10-25)。

## 2026-10-26｜R19：严格复评 R18 saved data；零时延数据不回答未知误差

- **决策编号与身份：** `D-2026-10-26-R19`。审查基线 `095d40996bd2a85c5d04b3c8db1b1e9528737b9d`，研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985`。R18 runner commit `014352ace1c4ad0bade0d759a099a47fe9ecfaa9`，Release build source commit `4c6d4d303621324f5e174db0ba1811c5691df2e2`，Production binary SHA `3328d7c61bc36b6d3b906692e355c46c328150c0399fa457e6f871bcb79abaf0`。
- **研究问题与范围：** 对 R18 seed606/707/808 × 6.7/0.5 m/s × 30/20 dB 共 12 个已保存场景，按冻结 `r19-task-eval-v1` 重算 ON final Detection 的 strict truth opportunities，并审查 OFF/TO、Gamma、CSI summaries、CFAR counts、TrackManager 与参数字段。没有 CUDA、没有新 IQ、没有 AI 训练。
- **直接证据：** 6.7 m/s、30 dB 的 9 个目标周期机会中，A0/C0 为 5/9、C1 3/9、C2-A 9/9、C2-B 6/9、C3-A 9/9、C3-B 3/9；20 dB 为 8/9、5/9、9/9、9/9、9/9、4/9。低速两档均为 9/9。各值为描述计数，不是统计 Pd。Mode-A 使用 paired OFF，不能按盲在线方法解释。R18 旧门 vs R19 strict 审计显示 seed606、6.7 m/s、30 dB 下 C0 为 24→2 条候选边、C3 Mode-B 为 23→1 条；旧 `3/3` 与 strict 命中差异来自门控定义，不能当成此次新实验中的物理退化。
- **质量/限制：** evaluator 29 项测试通过；12 个场景离线重算完毕。H0 observed false-hit fraction 仅作描述，empirical Pfa `NOT_EVALUABLE`；target-only complex CSI/SCNR 与 CFAR per-CUT 空间归因需重放；radial velocity `NOT_EVALUABLE`；缺少 `track_association_audit_v2`，ID-switch 根因不可识别。R18 所有 delay error 均为 0 ns。
- **判断：** 阶段 `PASS_WITH_LIMITATIONS`；研究问题的科学结论仍 `INCONCLUSIVE`，但下一步建议为 **CONTINUE（仅限一项离线证据统一复评）**。R19 不能回答未知通道误差是否降低 GMTI、Known correction 恢复多少或盲估计差距。历史 R8/R12 +4 ns 数据提供方向信号，但尚未在 R19 契约下统一复评。未建立 AI、低速目标保护或复杂杂波主线优先级。
- **下一项建议与停止条件：** 按 R19 `r19-task-eval-v1` 离线复评 R8 三 seed 与 R12 单 seed的 +4 ns 记录；身份/真值/逐期 Detection 不足时逐项标不可评估并提交最小 replay 设计，不自动运行 CUDA。R8 的 54 份 Detection 与 12 份 truth 路径当前在本机可读，但未纳入 Git evidence 包。若 strict 结果不能重现失配损失或 Known 恢复，暂停未知状态估计主线并重新评估核心瓶颈；建议未授权自动执行。
- **总纲与容量：** 未修改 Master Plan；blob 保持 `e637e3769bde7814298ff012d0f42301884e2985`。工作树约 2.0 GB，低于 20 GB；本阶段未清除用户现有数据。
- **来源：** [R19 总实施计划](phase_r/R19/00_master_execution_plan.md)、[复评结果](phase_r/R19/04_r18_baseline_task_reevaluation.md)、[机制审查](phase_r/R19/05_mode_a_mode_b_failure_mechanism.md)、[方向评估](phase_r/R19/07_research_opportunity_assessment.md)、[执行审计](phase_r/R19/09_execution_and_quality_audit.md)。

## 2026-10-26｜R20：未知 +4 ns 对任务有有限因果证据，静态估计不升为主创新

- **决策编号与研究总纲：** `D-2026-10-26-R20`；研究总纲 blob 保持 `e637e3769bde7814298ff012d0f42301884e2985`，没有修改正文。R20 评价器为 `r20-task-eval-v2`，与 R19 v1 分离。
- **问题与方法：** 修正 TrackManager result ID/period 归属、truth 与参数分母、present-invalid range_bin fallback、identity schema、ground-speed payload 资格/重复规则及航迹 lineage 定义；以物理 Doppler truth、独立斜距率 Doppler 和保存的 Production axis/PRF 正控，离线统一重评 R18、R8、R12。
- **直接证据：** R18 12-case 的 strict hit/opportunity/miss/hit fraction 与 R19 数值一致；14/84 条 R18 condition 的 post-confirmation match rate 从 1.0 更正为 0.5。Doppler TO 正控制 3/3 通过冻结 ±2 行门，A0 ON 轴/真值映射 3/3 闭合；588 行独立 range-rate 与 truth 频率的最大差为 `0.001013469 Hz`，冻结容差 `0.01 Hz`。R8 seed202/303 的 B 均为 0/3、A0/Known 分别 2/3 与 3/3；失配损失 L 中位数 5/6、范围 2/3–1，Known 回收量 G 同值，E=0。R12 seed404 为 B 0/3、A0/Known 2/3、D3/M1 各 3/3。
- **限制：** R8 seed101 缺保存的 Production Doppler axis，三个条件均不纳入统一命中结论；R8/R12 raw IQ 当前不可读，Known closure 只引用留存 manifest。CFAR OFF/ON/TO 有效 CUT counters 和 observed fractions 已从 diagnostics 提取，但统计 Pfa 仍因独立 H0 sampling unit/统计设计不足而不可评价。M1 跨 seed 重复性和真实硬件适用性未验证。单 seed 三个 target opportunities 不是三份独立重复。
- **裁决：** `CONTINUE` 仅限用户独立审查后考虑两个独立 seed 的窄 M1 validation；R20 任务本身结束。+4 ns 物理失配在三个可评价 seed 的相同场景中均对应 B=0/3，Known 在可评价 R8 seeds 与 R12 回到 A0 hit count，支持该场景存在任务损失及可恢复空间；这不构成总体 Pd/Pfa/统计显著性结论。R12 M1/D3 检测各比 Known 多 1 个机会，但共同成功机会参数 RMSE、输入 F2 closure 仍落后 Known，方向不翻转为静态估计主创新。
- **对长期目标与 AI：** 不调整 GMTI 研究总目标；维持未知物理状态 characterization 作为待验证模块，固定静态 delay estimator 保留作传统 baseline。没有确定性方法稳定失败证据，不训练 AI；低速与复杂杂波也不是本次变量，不能据此改变排序。
- **下一项与停止条件：** 只有用户/ChatGPT 审查确认后，才考虑固定场景的两独立 seed A0/B/Known/M1 Production 复核，并保存实际 axis、raw inputs、identity、Detection/TrackManager。若失配与 Known 恢复不重复，停止该 error→task claim；若 M1 不重复收益或持续有参数/closure gap，停止扩张窄估计支线并回到公平传统 Baseline 评价；无稳定确定性 residual 时不进入 AI。
- **来源：** [R20 方向裁决](phase_r/R20/09_research_opportunity_and_direction_decision.md)、[R8 复评](phase_r/R20/07_r8_harmonized_nonzero_delay_causal_review.md)、[R12 复评](phase_r/R20/08_r12_deterministic_estimation_capability_review.md)、[机器结果与身份及紧凑输入包](phase_r/R20/evidence/)。

## 2026-10-27｜R21：固定 +4 ns 时延任务损失在两 seed 重现；M1 作为有界确定性候选保留

- **决策编号与总纲：** `D-2026-10-27-R21`。研究总纲 blob 保持 `e637e3769bde7814298ff012d0f42301884e2985`；本阶段未修改总纲正文。
- **问题与范围：** 以 `r21-task-eval-v3` 修正 TrackManager lineage、Doppler 逐机会映射、truth range-bin 与 evaluability 状态；对两个独立 seed 的 6.7 m/s、30 dB、+4 ns 连续面积地杂波场景执行六方法 × ON/OFF/TO Native CUDA Production pilot。没有增加 seed、训练 AI、修改算法或启动 R22。
- **直接证据：** seed1001/1002 的 A0、Known 各 2/3 命中，B 分别 1/3、0/3；R9 fixed D3、Huber D3、M1 分别 2/3、3/3。Known F2 相对 A0 RMS 约 `8.76e-5`、`8.82e-5`，通过 `1e-3` 门；B F2 RMS 约 0.328。M1 在两个 seed 的共同成功机会 angle/position RMSE 以及 F2 残差均优于 R9/Huber，但角度/位置仍差于 Known，F2 RMS 为约 0.0123/0.0402。ground-speed 仅 n=1/2 且排序不稳；radial velocity 无有效估计。统计 Pfa 因缺独立 H0 抽样单位不可评估。
- **实验身份与异常：** 两 seed 各 18/18 Production branches passed；seed1001 外层 wrapper 在分支完成后因 `KeyError('case_manifest')` 报失败，状态原样保留，并用修复后的 evaluator replay 评估已完成 CUDA 产物；seed1002 外层运行完成。Binary SHA 为 `9ffc232966bd92a39edfb39b90730851014dfa1ae7237a4ac172a764f31cc566`，`use_corex=false`。
- **裁决：** 阶段 `PASS_WITH_LIMITATIONS`。固定静态时延估计 `CONTINUE` 仅限作为有界确定性候选/传统 baseline；不认定论文创新或总体 GMTI 性能收益。广义未知物理状态 `NOT_VERIFIED`；`AI_ENTRY_GATE=FAIL`；`PERFORMANCE_VERIFIED=false`。两个 seed 只提供描述性可行性证据。
- **方向与停止条件：** 先完成 ChatGPT 独立审查；若用户决定继续，只建议先离线分解 M1–Known 的 F2 复数残差，不新增 CUDA/seed。若离线残差结构不能支持稳定、任务相关且超越简单 D3 的确定性改进，则停止静态时延研究重点并回到共同 Production 条件下的强传统 GMTI baseline 瓶颈判别。低速保护和复杂杂波本轮未区分，不提升为新主线。
- **测试与结果：** 定向 R19/R20/R21 测试共 `111 passed`；结果、配置、报告和图见 [`phase_r/R21/README.md`](phase_r/R21/README.md)。
- **空间清理：** 通过 CRC 和 SHA 审计后清理了两 seed run 中可再生的重复 `.bin/.npy`，保留闭合必需的 raw A0/B、六方法 ON input 和 ON CSI arrays；工作区由约 16 GB 降至约 6.7 GB，详见 [`phase_r/R21/evidence/cleanup_ledger.md`](phase_r/R21/evidence/cleanup_ledger.md)。

## 2026-10-27｜R22：停在 PKR reference support gate，不外推单周期 pilot

- **阶段状态：** `INCONCLUSIVE / STOP_AT_ENGINEERING_GATE`。研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。R22 完整 screening/confirmatory matrix 未执行。
- **真实执行：** seed900101 完成零时延 20 目标 Native CUDA smoke；seed900202/900203 为 2.5 m/s、20 dB、+4 ns、20 目标、单 beam、单周期的 Native CUDA pilot。seed900203 manifest 有 36 条方法/角色记录，30 passed、6 `NOT_EVALUABLE`。
- **有效杂波：** seed900203 A0_ON 连续面积杂波为 130 packets / 650,892 samples，均值功率 0.0227563850584。A1 的直接注入计数为零，是因其复用 A0_ON 生成的 C+N 背景；场景 manifest、背景路径、`matched` mapping 和 causal triplet 支持配对来源，详见 R22 `area_pairing_audit.json`。
- **停止根因：** PKR 配置 `range_band_bins=6`、`min_support=8`；两个 estimator 分支生成 26,637 reference groups，support=6 的 26,598 组、support=3 的 39 组全部 `insufficient_phase_support`，valid groups 为 0。生产 scan beam quality gate 失败，未输出 CSI tap，A0/PK/PKR residual closure 不可评价。没有降低 min-support 或生产质量门。
- **方向边界：** 两个 seed 的一周期 C0 hit 分别为 4/20、1/20；对应 A0 为 17/20、16/20。Known 仅在 seed900203 有 16/20，盲方法也仅作 seed900203 描述。不能据此报告统计 Pd/Pfa、一般 Known recovery 或盲估计差距；AI 必要性未建立；低速/复杂杂波优先级没有被本实验检验。
- **下一步：** 先做 ChatGPT 独立审查。若用户决定继续，仅建议一项离线 PKR grouping/support contract 审计，保持两个门槛不变；在该问题闭合前不扩 seed、不跑完整矩阵、不训练 AI。
- **证据：** [R22 导航](phase_r/R22/README.md)、[阶段方向裁决](phase_r/R22/06_scientific_decision.md)、[执行质量审计](phase_r/R22/07_execution_and_quality_audit.md)与[ChatGPT 审查提示词](phase_r/R22/CHATGPT_REVIEW_PROMPT.md)。

## 2026-10-28｜R22 V1A：133-bin robust gamma reference coverage gate 未通过

- **决策编号与总纲：** `D-2026-10-28-R22-V1A`。研究总纲 blob 保持 `e637e3769bde7814298ff012d0f42301884e2985`，没有修改总纲正文。
- **问题与执行身份：** 评估 0 ns 无误差参考下，20 targets/10 periods 的 Native CUDA Production 链能否通过已冻结的 C4/PKR robust gamma support gate。源码 commit `91cb5b1de8c2831073465e9192c1a385f0e0e25a`；V1A 设计 SHA `b7613779c4031036e34b8929bfd9525e1f846d8d87d616e00050ffe34b4b5c29`。Stage2 与 Production binary SHA、设备和执行记录见 V1A 复测报告。
- **直接证据：** Stage2 生成 1300 continuous-area packets / 6,508,782 samples，实测均值功率 `0.0225128995081`，area gate 与 causal triplets 通过。41 条方法/角色记录中 24 条通过；4 个 C4/PKR reference 主分支实际运行且 Production return code 为 0，但 reference validation 不通过；8 个依赖分支因此未运行；5 个 0 ns 物理校正记录正确标为不适用。133-bin 分组下，Mode-A/OFF 有 15/12,090 行在 robust 相位筛选后 support 为 3–7，Mode-B/ON 有 11/12,090 行为 5–7；源码显示这些行筛选前均已有至少 8 个非零交叉项，冻结 `min_support=8` 未放宽。直接触发点为 ±0.35 rad 相位一致性筛选后的支持不足，底层物理原因未确认。
- **裁决：** V1A engineering matrix `GATE_FAILED`，12 个工程 case 计划中仅一个 0 ns case 执行。`EVALUABLE=false`、`PERFORMANCE_VERIFIED=false`；+4 ns、其余工程 seeds、screening、confirmatory、40-target stress、3-target bridge 和独立 H0 均未启动。停止算法性能比较，不将 case 结果解释成未知时延任务退化、Known 恢复量、盲估计差距或 AI 证据。
- **对研究方向的影响：** 本次确认该 seed 少数 133-bin group 在 robust phase consistency 筛选后无法提供完整 reference；这不是几何稀疏的证据，且低相位一致性的物理原因尚未确定；它不是对未知误差科学问题的否定，也不支持改投低速目标或复杂杂波研究。AI 必要性仍未建立。
- **下一步与停止条件：** 先进行 ChatGPT 独立审查。只有用户决定继续后，才建议离线审查 support-group 覆盖、输入资格与 reference contract；任何新分组/有效区域规则需记录空间分辨率代价、缺组语义和评价分母，形成新设计版本后再运行。不得降低 support、CFAR 或 beam-quality gate，不得静默回退 Current。
- **证据与空间：** [V1A 工程门复测记录](phase_r/R22/11_v1a_engineering_gate_result_20261028.md)及[精简 Production 审查包](phase_r/R22/evidence/extension_engineering_v1a/seed1930101/README.md)。删除 921 个可再生 binary 共 `4,429,702,312` bytes，原始 SHA 清理账保留于本机输出目录；worktree 清理后约 6.9 GB，小于 20 GB。完整 ChatGPT 审查要求见 [R22 ChatGPT 提示词](phase_r/R22/CHATGPT_REVIEW_PROMPT.md)。

## 2026-10-29｜R22-S1：完成组级离线审计，逐单元归因待补

- **决策编号与依据：** `D-2026-10-29-R22-S1`。用户转交的 R22 screening 独立审查和 [R22-S1 离线诊断](phase_r/R22/support_failure_diagnostic/README.md)；总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未变。
- **原假设与证据：** 单 seed 的高 SNR 目标可能污染 C4 ON reference。1,560 组 ON20、ON30 与 OFF30 gamma 身份可对齐；失败组支持数分别为 25、7、55。失败目录的 `.bin/.npy/.npz` 和逐单元 failure-cell 记录不可用，相位校正 `.f32` 不能代替 F1/F2；组级记录不足以唯一确认目标污染。
- **裁决：** `CONTINUE` 总纲既定的传统方法能力边界与瓶颈归因；R22 screening 保持 `GATE_FAILED / INCOMPLETE`，不覆盖原 C4 失败。AI entry gate 仍为 `FAIL`；不改变长期目标，不建议据此修改总纲。
- **下一步与停止条件：** 离线 S1 已记录资料不足与最小补采方案，等待用户决定是否批准新诊断实验。若获批准，先用固定选区旁路 tap 采集配对输入，验证身份、非侵入性与原失败重现；若这些门不通过，停止归因并保留失败记录。未执行新 CUDA、未修改算法及冻结阈值，不自动重启矩阵。

## 2026-10-29｜R22-S1c：共同 OFF CSI 相位缩小单组 C4 support gap

- **决策编号与依据：** `D-2026-10-29-R22-S1C`。用户批准 ChatGPT 独立审查提出的 S1c 局部反事实；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 不变。
- **执行身份：** 分支 `codex/unknown-system-error-next-stage`；Production 执行源码 commit `0189933420d73bb04c3a466e633bd664a23871c0`；Native CUDA `USE_COREX=OFF` binary SHA `16cb0f2d35596ff98ab8bdcbc9571b972b99e217053cf0b1b7f6b49168c8c998`。只复用 seed1932001、2.5 m/s、+4 ns、20 targets、SNR20/30 的 GMTI05 输入；Stage2 未重跑。
- **科学问题：** 将两种 SNR 的 ON CSI range-phase 统一为相同 target-free OFF 向量后，选定 C4 Robust DDC-RB group 的 support=25→7 是否仍出现？
- **关键执行证据：** 五个单期 Native CUDA Production 分支均 return code 0；实际 XML 保留 `min_support=8`、相位门限0.35 rad、133-bin 分组。十期 OFF 输入在两场景的 SHA 列表逐项一致。每个 CSI/Gamma trace 有五阶段×133个单元；Production 输出的 support/coherence/Gamma 与基于 selected-cell CSV 的 C++ 规则重算一致。counterfactual 使用的 CSI phase 与 OFF 输出逐字节相同，raw phase 与各自 ON baseline 字节相同。
- **直接结果：** 各自 ON CSI phase 下 SNR20/30 support 为25/7，coherence为0.2028995671/0.1172000323；共同 OFF phase 下为21/22，coherence为0.1855220752/0.0228710435。两条件 support gap 从18降到1。SNR30 在 privileged common OFF phase 条件下跨过冻结support门；此事实不能把其原始 ON reference 状态改写为成功。
- **因果边界：** 可评估的是这一固定输入组的 support 对 CSI phase 向量替换敏感；该介入解释了大部分观测到的组间 support 差。不能唯一判定 ON phase 向量为何偏离 OFF（目标分量、CSI估计过程或交互），不证明目标污染唯一根因；paired OFF 是 privileged diagnostic reference，不代表在线部署能力。没有 task-Pd/Pfa、幅相保持、SCNR或速度/方位性能比较。
- **方向与停止：** R22 screening 仍 `GATE_FAILED / INCOMPLETE`；本次 `PERFORMANCE_VERIFIED=false`。不降低门槛、不修订算法、不恢复全矩阵、不训练AI。先提交 [S1c 结果](phase_r/R22/support_failure_diagnostic/S1C_SHARED_OFF_PHASE_RESULT.md)作 ChatGPT 独立双层审查，再由用户决定是否开展更窄的 ON CSI phase 误差来源诊断。
- **来源：** [S1c 报告](phase_r/R22/support_failure_diagnostic/S1C_SHARED_OFF_PHASE_RESULT.md)、[紧凑 CUDA 证据包](phase_r/R22/support_failure_diagnostic/evidence/s1c/v2/)、[首轮失效说明](phase_r/R22/support_failure_diagnostic/evidence/s1c/ATTEMPT1_INVALIDATION.md)。


## 2026-10-31｜R22 H0：冻结的 30-seed 独立虚警侧矩阵完成

- **决策编号与范围：** `D-2026-10-31-R22-H0`。按用户指示恢复冻结的 case-level matrix 并清理已归档 raw 数组；没有改变设计、门槛或算法。研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 保持不变。
- **执行身份：** 分支 `codex/unknown-system-error-next-stage`；矩阵/Production 执行源码 commit `a688ca52616cc380b07810d4f8fbd79ed73d46bc`；seed-clustered 分析脚本随本次审查交付提交提供；本机 Native CUDA，`USE_COREX=false`。Stage2 SHA-256 `47fa5ec34ca15cdc4edeb35226eefa941a78ee344aa2311e5e7984c811dcb40f`；Production SHA-256 `d9e4d2e0b8429c5415e94be1af0230f3c0148455c394dc6d661e7e6c13a4ad1e`。
- **完成状态：** 30 个独立 seed、60/60 唯一 0/+4 ns case；matrix `COMPLETED`，analysis `COMPLETE_EVALUABLE`。每 seed 按 `observed_cut_hit_count / valid_cut_count` 计算经验 CUT-hit fraction；10,000 次 seed-level bootstrap，配对重抽样保留 seed 对应关系。60/72 方法/条件摘要、24/36 配对摘要可评价，其余为 0 ns 不适用项。
- **杂波与可比性：** 60 个 `A0_ON` case 均通过面积杂波 gate，每 case 1,300 packets、6,508,782 samples；30/30 seed 对的面积功率、几何、相关性和噪声审计字段匹配。结果只覆盖无目标的经验 CUT-hit fraction，不是系统 Pfa 或 target Pd；不同 CUT 区域方向并不一致。
- **执行与清理：** 恢复按 case 创建新 attempt，未实现单个 Production branch 的内部断点续算。Matrix 保留 63 条 attempt 记录，3 个中断现场有 compact audit archive。清理 72,060 个完成 case 生成路径（472,370,816,936 bytes）及 3 个中断 attempt（21,830,424,640 bytes）；60 个 compact case ZIP 共 180,896,331 bytes 暂留本机供独立审查，未上传 GitHub。外部训练期间 GPU 高负载，最低可用显存约 393 MiB；无 OOM/CUDA 错误，不将设备观察当作性能基准。
- **裁决：** H0 `IMPLEMENTED=true`、`EXECUTED=true`、`EVALUABLE=true`；GMTI target-task `PERFORMANCE_VERIFIED=false`。R22 target-present screening 仍 `GATE_FAILED / INCOMPLETE`（C4 Mode-B ON support=7<8），H0 不解除门控。`AI_ENTRY_GATE=FAIL`；未知误差目标任务收益、低速目标和复杂杂波优先级仍未由本 H0 证明。
- **下一步与停止：** 仅提交精简证据和固定 commit 给 ChatGPT 完成双层独立审查；审查返回前不启动实验。审查结束后再按 cleanup ledger 清理本地 case ZIP，并核验项目目录低于 20 GB。没有修改研究总纲、没有启动 AI 或其他新研究任务。
- **证据：** [H0 最终报告](phase_r/R22/18_h0_false_alarm_checkpoint_20261030.md)、[V4 独立审查提示词](phase_r/R22/CHATGPT_REVIEW_PROMPT_V4.md)、[最终精简证据](phase_r/R22/evidence/h0_final_20261031/README.md)。

## 2026-10-31｜R22-S1d：CSI 相位向量来源改变单组 frozen support

- **决策编号与总纲：** `D-2026-10-31-R22-S1D`。用户批准的范围是对 R22 C4 support 失败做局部因果诊断；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **执行身份：** 分支 `codex/unknown-system-error-next-stage`，源码 commit `461fbd949ea7c024c28f30e7aea36ae9642a4456`；Native CUDA Release、CUDA 12.4、架构75、`USE_COREX=OFF`；Production binary SHA-256 `c7db0d12f930b297851f1b3b53f3e56de5caf0fa90394595de0b8babf7d7c9de`。只复用 period_0004 / GMTI05 的 SNR20、SNR30 与 paired OFF 输入，没有重跑 Stage2。
- **直接证据：** 7个 Production 分支均返回0；选定组为 beam50/az52/range1065–1197，冻结 `min_support=8`、phase residual `0.35 rad`、133-bin 不变。SNR20自身ON、SNR30自身ON、SNR20向量应用于ON20、OFF向量应用于ON20、SNR20向量应用于ON30、OFF向量应用于ON30、OFF自身拟合的 support 分别为25、7、25、21、11、22、55。逐cell按 Production 输入复数值重算的支持数与 CUDA 记录一致。
- **裁决边界：** SNR30 的 ON 观测在交叉应用 SNR20 ON / paired OFF 相位向量后 support 由7变为11/22，证明该固定组对向量来源敏感。保留集合并不等同，SNR30 native 7格与 OFF向量22格无交集。该反事实不能识别 ON CSI 相位变化的唯一物理原因；paired OFF 是 privileged diagnostic reference。无 Detection、Pd/Pfa、SCNR、目标保持或估计误差比较，`PERFORMANCE_VERIFIED=false`。
- **状态与下一步：** R22 target-present Screening 仍 `GATE_FAILED / INCOMPLETE`；matrix runner 明确拒绝对该状态执行 `--resume`，本次没有续跑矩阵或跳过失败 case。先提交 [S1d 结果](phase_r/R22/support_failure_diagnostic/S1D_PHASE_VECTOR_CROSSOVER_RESULT.md)及紧凑 Production 证据供 ChatGPT 双层审查。审查前不扩大实验、不改 C4、不训练 AI；审查完成后按清理台账删除本地无效周期试跑和已归档可再生输出，并复核项目占用低于20GB。

## 2026-10-31｜R22-S1e：当前 Mode-B 配对 ON/OFF/TO 相位与复数闭合诊断

- **决策编号与总纲：** `D-2026-10-31-R22-S1E`。用户授权在 GPU 并发使用期间运行一个最小配对三角色诊断；不恢复 target-present matrix、不改研究总纲。总纲 blob 仍为 `e637e3769bde7814298ff012d0f42301884e2985`。
- **执行身份：** 实验输入/报告 HEAD `9bb8c351d2d4ca8910a92f079d239a74ccbdddb2`；运行时 runner SHA-256 `f1aa85ec70454932622145bdb0278273e524b612af5fb4378abdcbb990dbae4f`。Production source commit `461fbd949ea7c024c28f30e7aea36ae9642a4456`，Native CUDA Release、`USE_COREX=OFF`，binary SHA-256 `c7db0d12f930b297851f1b3b53f3e56de5cafef0fa90394595de0b8babf7d7c9de`。复用 seed1932001/SNR30/+4 ns 的 GMTI05 配对输入，未重跑 Stage2。
- **执行与评价：** ON/OFF/TO 三个当前 Mode-B Production 分支均 return code 0。C4 support 为7/55/14，Production Gamma 与 selected-cell 独立重算一致；ON 继续 `NOT_EVALUABLE`，冻结门槛8未降低。CFAR geometry 每支有527,280 valid CUT，false counts 因需要 truth join 均不可评价。
- **机制证据：** 相位校正前 `ON−OFF−TO` F1/F2 相对 L2 为0.00937/0.01806；各角色 CSI range-phase 校正后 F2残差为0.78770。TO-only 能量约71%落在目标真值距离格，但 ON/OFF phase vector差在目标格均值1.727 rad，其他格1.833 rad。支持角色相关 CSI phase correction是近端机制；不唯一判定目标污染、全局 CSI 响应或目标/背景交互各自贡献。没有 GMTI task-performance 结论。
- **裁决与下一步：** `IMPLEMENTED=true`、`EXECUTED=true`、`EVALUABLE=true`（仅固定组机制指标）、`PERFORMANCE_VERIFIED=false`。R22 Screening 保持 `GATE_FAILED / INCOMPLETE`，`AI_ENTRY_GATE=FAIL`。唯一下一步是提交 S1e 固定快照供 ChatGPT 双层审查；审查返回前不再启动实验。审查后按 cleanup ledger 清理可再生本地输出，并实测项目占用是否低于20 GB。
- **证据：** [S1e 结果报告](phase_r/R22/support_failure_diagnostic/S1E_MODEB_ROLE_TRIPLET_RESULT.md)、[精简运行证据](phase_r/R22/support_failure_diagnostic/evidence/s1e/)和[固定快照 ChatGPT 审查提示词](phase_r/R22/support_failure_diagnostic/CHATGPT_REVIEW_PROMPT_S1E_20261031.md)。审查快照固定为 `d2462657803375c3b0ebf45076d8eb4b94d63a8e`。

## 2026-11-05｜R22-S1e 独立审查完成；提出 V3 方法级可评价契约

- **决策编号、快照与总纲：** `D-2026-11-05-R22-S1E-REVIEW`。审查研究快照为 `d2462657803375c3b0ebf45076d8eb4b94d63a8e`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 保持不变。
- **独立审查裁决：** S1e `PASS_WITH_LIMITATIONS`；C4 ON/OFF/TO support=7/55/14，单组 support 和 CSI phase-vector 来源的敏感性可评价。目标污染不是已证实的唯一根因，复数闭合残差不是目标能量损失比例，本阶段没有GMTI任务性能结论。R22 V2 target-present screening 继续为 `GATE_FAILED / INCOMPLETE`；`min_support=8` 不变，不强制续跑、不回退Current。
- **V2离线重分类：** 按V2冻结适用性，对18个终态case（17 PASSED、1 GATE_FAILED；均为seed1932001）读取并校验compact ZIP。CRC 18/18通过；17个成功ZIP匹配matrix SHA，失败ZIP匹配checkpoint provenance SHA。area gate 18/18、+4 ns triplet 9/9通过；270个适用ON方法单元中269个可评价，唯一缺项是C4 Mode-B。该单seed子集不是统计重复。C4缺失导致全方法valid-CUT/unique-hit汇总仍不可评价，故不恢复全方法排名或Pfa结论。
- **研究判断：** 总体GMTI方向 `CONTINUE`；未知物理状态、低速目标、复杂/非平稳杂波均未由本审查升级为已证实主瓶颈。`AI_ENTRY_GATE=FAIL`。不修改研究总纲。
- **下一项建议：** 提交 [R22-V3方法级可评价性契约草案](phase_r/R22/20_v3_method_level_evaluability_contract_draft_20261105.md)，将全局输入完整性与每方法可评价覆盖分开，并保留V2所有门槛、结果与失败现场。V2离线复核见[报告](phase_r/R22/19_v2_screening_method_level_offline_dry_run_20261105.md)。这是草案：没有实现runner/evaluator，没有启动CUDA。实现V3状态机需用户明确批准草案范围；任何新的CUDA screening须等V3设计独立冻结并取得明确运行授权。
- **审查后空间清理：** 删除8个S1b–S1e本机运行树，共释放 `11,356,172,288` allocated bytes。保留S1b–S1e紧凑Git evidence、报告、配置、分析脚本和哈希审计；S1原始Stage2 IQ/完整运行树需重建才可重放。保留V2 compact archives和失败ZIP供V3离线工作。详细路径和理由见[R22 cleanup ledger](phase_r/R22/evidence/cleanup_ledger.md)。

## 2026-11-06｜更正 R22 V3.1 设计哈希语义；V3.2 仅补充文件级身份

- **更正编号与证据身份：** `CORR-2026-11-06-R22-V3.1-DESIGN-DIGEST`。V3.1 matrix manifest 位于 `phase_r/R22/evidence/v3_1_early_stop_20261106/matrix_manifest.json`；冻结设计为 `phase_r/R22/config/r22_extension_experiment_design_v3_1_resource_replay_20261106.json`；runner 定义见 `scripts/phase_r/r22_experiment_matrix.py::_design_digest()`。
- **更正事实：** manifest 的 `design_sha256=696dce5b18fab9209f57c7d49922ff3c1ae4ea52f0a524c34cede8e8b933e635` 是解析后的 JSON 按排序键、紧凑分隔符规范化后计算的哈希；对已提交 V3.1 JSON 使用同一算法重算，结果完全一致。V3.1 JSON 的原始字节 SHA 为 `26e202fca197ae1f62cfad099cdf895de7b834eed1622c553e80b8cd2b94a839`。此前将两种输入语义不同的哈希直接比较并称未找到设计文件，是审计解释错误。
- **修正后的身份判断：** V3.1规范化设计内容身份已验证；旧 manifest 未单独保存运行时解析路径与原始文件字节 SHA，因此该文件级来源字段未记录。该更正不改变 V3.1 `UNKNOWN_STOP`、6/288执行状态、已确认OOM、另外两项失败根因未知、不可续跑、无性能结论等事实。
- **V3.2 当前设计决定：** 继续使用独立版本/新输出根并从队列起点开始，原因是V3.1为终态且完整筛选未完成；不继承V3.1 case。V3.2同时保存规范化设计SHA、原始文件路径/字节SHA、GPU资源和compute-process快照。科学因素与质量门保持不变；CUDA尚未启动，最近GPU核验显示外部训练PID 347130仍运行。
- **磁盘状态与清理规则：** 检查时工作树约3.4 GiB、`outputs/`约2.1 GiB、文件系统约17 GiB可用。V3.2尚无实验产物；运行时逐case先验证compact ZIP的SHA/CRC再删除可重建raw。未知历史输出不因体积大而自动删除。
- **方向与总纲：** 仅纠正证据解释并补充执行身份记录，不形成新的算法结论，不改变研究方向，不修改研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985`。

## 2026-11-09｜R22 V3.2：Unknown +4 ns 退化获全量筛选支持；部署估计仍未验证

- **决策编号与身份：** `D-2026-11-09-R22-V3.2-SCREENING`。分支 `codex/unknown-system-error-next-stage`；实验源码 commit `74bccce61f3ec2f74746512d67271c815ce6a3a8`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。设计 raw SHA `9fcc56e27c3a78a96ccfbecdf6ef1b3098fb1298d4bac9886058ea9af6081063`；Native CUDA Production binary SHA `d9e4d2e0b8429c5415e94be1af0230f3c0148455c394dc6d661e7e6c13a4ad1e`。
- **原问题与执行：** V3.2 冻结 12 seeds × 4 speeds × 3 SNR × 2 delays，共 288 case / 4,320 applicable ON method units；本机 CUDA 全部完成。255 case `PASSED`、33 case `PASSED_WITH_METHOD_GAPS`。全部 288 个最新归档通过校验，raw 按 archive ledger 清理。
- **关键结果：** +4 ns 下 A0 命中率 69.73%，C0 Current 11.69%，PK Known 69.73%；P1 OFF-only blind delay 69.59%，P2 Mode-A 71.11%。P1、P2 Mode-A 的平均 recovery ratio 分别 99.77%、99.69%，但估计器使用配对 target-free OFF，故只作为诊断性恢复，不证明 target-present 在线部署。P2 Mode-B 仅 1/12 seed 具完整 triplet，不排名。
- **质量与未闭合项：** C4 Mode-B、PKR Mode-B、P2 Mode-B 合计 49 个 `insufficient_robust_support` 缺口，保持不可评价；独立 H0/Pfa、目标专属复数幅相、有效径向速度和确认性性能未完成。CSI ROI/false-CUT 仅作诊断。
- **方向决定：** `CONTINUE` 有界物理时延/通道状态估计及任务级验证；低速目标和复杂杂波没有证据要求成为主线；`AI_ENTRY_GATE=FAIL`。研究总纲不修改。
- **下一项建议：** 先拟定最小确认性设计，约束估计器只使用部署可得的 target-present 多通道观测，并加入独立 H0、target-only complex response 和共同机会参数评价；本建议不自动授权 CUDA。
- **证据：** [执行与结果报告](phase_r/R22/27_v3_2_screening_execution_report_20261109.md)、[方向评估](phase_r/R22/28_v3_2_preliminary_direction_assessment_20261109.md)、[紧凑 GitHub 审查包](phase_r/R22/evidence/v3_2_screening_20261106/README.md)、[ChatGPT 审查提示词](phase_r/R22/CHATGPT_REVIEW_PROMPT_V3_2_SCREENING_20261109.md)。

## 2026-11-09｜R22 V3.3：target-present 确定性校正检测接近 Known，参数残差尚待完整确认

- **决策编号与身份：** `D-2026-11-09-R22-V3.3-RESIDUAL-AUDIT`。V3.2 实验源码 commit `74bccce61f3ec2f74746512d67271c815ce6a3a8`；设计 SHA-256 `9fcc56e27c3a78a96ccfbecdf6ef1b3098fb1298d4bac9886058ea9af6081063`；V3.2 archive index SHA-256 `a5bd66302acc12ac410ad4f8560ecd7e137ba40d4e54a09abd7eaadcf4d8bdd1`。研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **范围与清理：** 对144个 `+4 ns` compact case ZIP 做只读离线复核；使用中的归档 SHA 与索引一致、每 case 有效面积杂波为1,300 packets / 6,508,782 samples。未运行 Stage2/Production/CUDA/AI，未复制、解压、删除或改写归档。本轮分析输出约4.5 MB；仅删除本轮生成的 Matplotlib 临时缓存。工作树约4.8 GiB，低于20 GB最终上限。
- **核心结果：** A0 / Current / PK Known 命中率分别69.729% / 11.694% / 69.729%；target-present Fixed D3 / Huber D3 ON / M1 为69.705% / 69.767% / 69.767%。Known−Current恢复空间58.035个百分点；三种 target-present deterministic 方法恢复比例约99.97%–100.07%，只作筛选描述。period 8 四方法共同成功参数机会1,982/2,880；M1方位/位置RMSE为0.03197°/48.48 m，PK为0.01782°/27.08 m。全十周期共同参数、共同地速、有效径向速度及 target-only复数幅相不可评价。
- **阶段裁决：** 离线审计 `COMPLETE`，算法 `PERFORMANCE_VERIFIED=false`，不声明显著性。研究方向 `CONTINUE` 有界 deterministic target-present 估计的确认性评价；`AI_ENTRY_GATE=FAIL`。当前证据不支持转到低速保护或复杂非平稳杂波。
- **唯一建议：** 若用户批准，先冻结 output-complete R22-V4 确认性契约（建议30 seeds × 3 speeds × SNR20 × 0/+4 ns，共180 case），保存全十周期 Detection/TrackManager lineage、目标专属复数响应、共同参数机会和独立 H0定义。此建议不授权 CUDA；本阶段结束后停止。
- **证据：** [V3.3 最终研究报告](phase_r/R22/V3_3_residual_task_gap_audit/FINAL_RESEARCH_REPORT.md)、[离线审计导航](phase_r/R22/V3_3_residual_task_gap_audit/README.md)、[机器证据](phase_r/R22/V3_3_residual_task_gap_audit/evidence/manifest.json)。固定快照及 ChatGPT 独立审查要求见同目录 `CHATGPT_REVIEW_REQUEST.md`。

## 2026-11-10｜R22 V3.3 补充复算：全周期位置共同成功可评价

- **决策编号与身份：** `D-2026-11-10-R22-V3.3-POSITION-OPPORTUNITY-RECOVERY`。输入仍为 V3.2 冻结设计 `9fcc56e27c3a78a96ccfbecdf6ef1b3098fb1298d4bac9886058ea9af6081063`、archive index `a5bd66302acc12ac410ad4f8560ecd7e137ba40d4e54a09abd7eaadcf4d8bdd1` 与实验源码 commit `74bccce61f3ec2f74746512d67271c815ce6a3a8`。研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **更正与方法：** 旧版 V3.3 报告将全周期参数共同成功统一标为不可评价。离线审计发现，compact archive 的 `target_associations.csv` 含冻结 evaluator 保存的逐机会 `position_error_m`；分析器据此构造全周期位置 own/pairwise/four-way 成功集合，并对每个四核心方法 case 的 RMSE和有效计数与归档 `parameter_metrics.csv` 核对。576/576 parity 通过，0 mismatch。该复算只恢复全周期位置指标；角度、斜距、折叠 Doppler仍缺完整 Detection lineage。
- **新增结果：** 四方法位置共同成功19,682/28,800（68.340%）。M1 相对 PK Known 高18.387±4.503 m、相对 Fixed D3 低13.979±4.133 m；M1 对 Fixed 的差值在12/12 seed方向一致。Huber 相对 Fixed 低7.493±4.126 m（12/12同向）。这些是筛选描述，不是显著性、实机性能或部署收益。
- **方法信息边界：** Huber/M1估计器输入为target-present、truth-free的ON侧C1/C2，但源码确认拟合使用完整十周期（1,300 pulses）batch输入；后续周期可能参与较早周期的校正。实时因果可用性与独立估计耗时未验证。
- **质量与资源：** 144/144 使用 ZIP SHA 与冻结索引一致，144 case连续面积杂波计数为正；新增离线证据约6.1 MB。未运行 CUDA/Stage2/Production/AI；未复制、展开或删除ZIP及其他用户数据。工作树约4.8 GiB，文件系统约11 GiB可用。
- **裁决与下一步：** V3.3 `OFFLINE_AUDIT_COMPLETE`，`PERFORMANCE_VERIFIED=false`。研究方向`CONTINUE`有界确定性方法确认；`AI_ENTRY_GATE=FAIL`，不转向低速保护或复杂杂波。下一步只建议冻结 output-complete R22-V4确认性契约并由用户另行决定是否运行；不构成CUDA授权。
- **证据：** [V3.3最终报告](phase_r/R22/V3_3_residual_task_gap_audit/FINAL_RESEARCH_REPORT.md)、[全周期位置比较表](phase_r/R22/V3_3_residual_task_gap_audit/evidence/position_all_periods_common_success_summary.csv)、[逐机会 parity 表](phase_r/R22/V3_3_residual_task_gap_audit/evidence/parameter_evaluator_parity.csv)及[机器 manifest](phase_r/R22/V3_3_residual_task_gap_audit/evidence/manifest.json)。

## 2026-11-10｜R22 V3.3 补充：十周期 Production 输出与方法级关联覆盖已复算

- **决策编号与身份：** `D-2026-11-10-R22-V3.3-PRODUCTION-OUTPUT-AUDIT`。输入仍为 V3.2 冻结设计 SHA `9fcc56e27c3a78a96ccfbecdf6ef1b3098fb1298d4bac9886058ea9af6081063`、archive index SHA `a5bd66302acc12ac410ad4f8560ecd7e137ba40d4e54a09abd7eaadcf4d8bdd1` 与实验源码 commit `74bccce61f3ec2f74746512d67271c815ce6a3a8`。离线分析源码 commit `957782747c9c4886733f70689f0a0d08d25f2da4`，脚本 SHA-256 `60eea069b0d6fbcd53c50e96424a65b0b69e536ce3d565434aa5ac753c772059`。研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **结果：** 13种方法×144个case的1,872个 Production 输出单元均有完整10周期 `cycle_metrics` 与 cluster lineage；18,720条逐周期记录均通过 Detection/selected candidate/cluster summary 计数一致性核对。1,841个方法×case的冻结 evaluator target association可评价，31个只具Production输出可评价；P2/C4/PKR Mode-B关联case数分别137/144、129/144、135/144。
- **解释边界：** 真值未关联最终 Detection 行按照 frozen evaluator 公式计算，不等于非目标簇、false cluster或系统Pfa。完整十周期 cluster-to-truth lineage不在compact ZIP中，非目标簇数仍`NOT_EVALUABLE`。方法关联覆盖不同，不作全方法未关联行数排名。Stage2/Production/CUDA/AI均未启动；144个ZIP未复制、解压、修改或删除。
- **质量与资源：** 脚本检查了完整周期数与分支输出行数；核心方法对归档保留的period 8 Detection明细逐行核验，未把此明细误作十周期明细。证据目录约6.96 MB，逐周期表gzip后约151 KiB；工作树约4.8 GiB，低于20 GB上限。仅删除本轮生成的4.2 MiB未压缩逐周期副本和本轮Matplotlib临时缓存。
- **研究裁决：** 该补充提高了任务输出计数和方法级覆盖状态的可见性，不改变 V3.3 screening 结论：`PERFORMANCE_VERIFIED=false`，不作统计显著性主张，`AI_ENTRY_GATE=FAIL`。继续有界确定性物理状态估计的确认性评价；低速保护/复杂杂波没有新证据支持提升为主线。下一阶段仍只建议冻结output-complete确认性契约，须由用户另行决定是否运行CUDA。
- **证据：** [十周期输出审计表](phase_r/R22/V3_3_residual_task_gap_audit/03_detection_and_opportunity_overlap.md)、[方法/周期输出 CSV](phase_r/R22/V3_3_residual_task_gap_audit/evidence/production_output_by_case.csv)、[压缩周期明细](phase_r/R22/V3_3_residual_task_gap_audit/evidence/production_output_by_period.csv.gz)、[机器 manifest](phase_r/R22/V3_3_residual_task_gap_audit/evidence/manifest.json)和[更新后的独立审查请求](phase_r/R22/V3_3_residual_task_gap_audit/CHATGPT_REVIEW_REQUEST.md)。

## 2026-11-13｜R22 V3.3 独立审查后：V4 确认性契约草案

- **决策编号与基线：** `D-2026-11-13-R22-V3.3-REVIEW-V4-CONTRACT-DRAFT`。工作分支 `codex/unknown-system-error-next-stage`；拟稿基线 commit `4a2f51aef8ecea2ff1eee5278d6cc93b36131560`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **审查结论承接：** V3.3 的位置筛选差值有方向性证据但不是确认性性能验证；Huber/M1 的全十周期 batch 输入不能证明在线因果性。C4 局部失败不构成新主线；长期 GMTI 主题继续，`PERFORMANCE_VERIFIED=false`，`AI_ENTRY_GATE=FAIL`。
- **本次决策：** 形成 `R22_EXTENSION_20261113_V4_CAUSAL_OUTPUT_COMPLETE_CONFIRMATORY_DRAFT`：30个预留 target seed × 3速度 × SNR20 × 0/+4 ns，共180个 target-present case；另拟30个未用 H0 seed × 2时延，共60个 H0 case。主要比较周期前缀 M1 与 Fixed D3；batch-10 M1 只作诊断，Known correction 只作 evaluator-only 上限。候选新 H0 seed `1936001–1936030` 初筛未见冲突，正式冻结前须完成全注册表/归档碰撞审计。
- **尚未闭合：** 工程定位 MDE、检测覆盖率非劣界值（及若用于成功宣称的航迹保护界值）必须由工程需求方/用户确定；不得用 V3.3 的筛选差值或关联门替代。周期因果 M1 与全周期输出/目标复数响应/H0 评价 schema 尚待源码审计和实现。完整输出大小未测，须先获用户授权进行独立代表性 CUDA/output-size pilot。
- **阶段与授权状态：** 契约 `DRAFT_NOT_FROZEN`；本阶段没有实现算法、运行 CUDA、训练 AI 或启动矩阵。用户当前授权覆盖契约草案与审查材料，不覆盖 CUDA。`CUDA_AUTHORIZED=false`，`AI_TRAINING=false`。
- **磁盘治理：** 项目目录约5.3 GiB，低于20 GiB最终上限；13 GiB可用盘空间。保留1.5 GiB V3.2 compact archive 与 V3.3 汇总证据，因为它们支持本次设计/审查；无证据表明当前可安全删除的大型重复结果，本次未删数据。V4 运行后允许中间占用超过20 GiB，最终审查清理后必须降至20 GiB以下，且保留必要记录、配置、审计和高价值结果。
- **交付入口：** [V4契约草案](phase_r/R22/31_v4_causal_output_complete_confirmatory_contract_draft_20261113.md)、[机器设计](phase_r/R22/config/r22_v4_causal_output_complete_confirmatory_draft_20261113.json)、[ChatGPT独立审查请求](phase_r/R22/CHATGPT_REVIEW_REQUEST_V4_CONTRACT_DRAFT_20261113.md)。下一步先审查草案并补齐阈值；任何 pilot 或完整矩阵须另获明确授权。

## 2026-11-14｜R22-V4 契约草案修订与磁盘清理记录

- **承接：** 保持 `D-2026-11-13-R22-V3.3-REVIEW-V4-CONTRACT-DRAFT` 的草案状态，不修改研究总纲，不授权 CUDA/AI。
- **基线方法身份：** 将 R9 固定 D3 明确为 `3.4099650318669545 ns`，来源是 R3 seed101 target-free `A1_OFF` C+N，原 IQ SHA-256 `d8bd8673c30605f3817e25e54e5b5659f2d7617f9bba1f27b769449a7e458bd6`；这是历史静态校正，不是 V4 case 的真值输入或盲估计。
- **信息匹配对照：** V3.3 中 M1−Huber 的位置 RMSE 筛选差为 `−6.524 ± 0.771 m`、12/12 seed 同向，但每 seed 汇总混合速度/SNR case，仅作设计背景。V4 草案新增 `HUBER_D3_CAUSAL_PREFIX` 次要对照，与 M1 使用同一当前/历史 ON C1/C2 前缀、几何、校正算子与 Production 门；在实现和来源冻结前不得声称可执行或性能收益。主要终点仍为 M1 Causal Prefix 对 Fixed D3；同信息对照不代替主比较。
- **筛选精度规划（非功效）：** 从 V3.3 opportunity audit 取 V4 候选层 `+4 ns / 20 dB / {0.5,2.5,6.7 m/s}`，按每 seed、每速度 pairwise-common-success RMSE 差再等权平均，M1−Fixed 为 `−11.146 ± 4.797 m`，M1−Huber 为 `−5.603 ± 0.985 m`（均为12/12方向同向）；同一机会表的 own detection coverage 差分别为 `+0.083 ± 0.495 pp` 和 `0.000 ± 0.333 pp`，其命中计数与本机 V3.2 case metrics 在108个 seed×speed×method行上核对相符。若旧 seed SD 转移到30 seeds，t(29)均值区间半宽约为位置1.79/0.37m、覆盖率0.185/0.124pp。两种估计器在筛选中均使用十周期 batch；投影不构成 MDE、非劣界值、因果效果或功效证明。
- **执行计数：** 保留180 target-present + 60 H0 场景 case identity；明确方法×角色展开约1,470条 Production branches，供完整输出 pilot 做资源估算。
- **阈值与授权：** 工程定位 MDE、检测覆盖率非劣界值仍待用户/工程需求方；V3.3 筛选差不得替代。M1/Huber 逐周期 runner、全周期输出 schema、seed 碰撞核查、输出大小 pilot 未完成。状态仍 `DRAFT_NOT_FROZEN`、`CUDA_AUTHORIZED=false`、`AI_TRAINING=false`。
- **周期因果源码审计：** 固定源码快照 `1063d67c96af7dbbe7fe871b3a56be0ca453b9b2`。当前 R22 将全部周期路径一次传入 M1；估计器拼接全部 C1/C2 samples。Huber D3 复用 M1 的第80百分位 support mask 与几何，做幅度加权 Huber phase-slope（12 IRLS，1.4826×MAD，1.345 cutoff；R21 gate为support≥8、span≥3 MHz且D3/M1 support一致），但现行 qualification 不检查 D3 delay-domain bound。Production runner 将一个 case 级 correction scalar 应用于全部周期。现有源码不是 V4 周期因果实现。契约新增逐周期有序 prefix、同输入配对、共享mask选择、Huber范围/fallback、当前周期单独校正、无未来数据审计与当周期显式 C0 fallback 的实现门。审计只读，未运行估计器/CUDA。
- **清理审计：** 项目目录约5.3 GiB（低于20 GiB最终上限）；删除 `.scratch/task5_targeted_gpu_zero_retry/manifest.json`（13,597 bytes，`not_started`、0 case）及空目录。保留其他有实际 Production 运行/诊断内容的 scratch、V3.2 唯一 compact archives、V3.3 证据和被 S1e manifest 引用的 `build_r22s1/GMTI_pipe_core`。所在文件系统仍约98%使用、可用约13 GiB；本次小清理不改变该显示。
- **Production 输出/归档源码审计：** 在同一 `1063d67` 快照中，`run_delay_stage1_formal.py::run_production_branch` 的本地路径请求十期输入、`track-debug-dump=on` 与 debug diagnostics，可生成全期 Detection 和 TrackManager 输出；但默认 `r22_compact_archive.py::_exclusion_reason` 排除全部 `track_debug_runs`，并只保留 ON `detection_results_GMTI09.csv`。现有 `evaluate_r3_minimal_cuda_causal_pilot.py::_target_transfer` 使用 CSI 后真值中心5×5 ROI，输出汇总复增益与逐期坐标/功率，没有逐格复数样本及完整 ROI/信号注入真值映射。故默认归档器与 helper 均不满足 V4 完整审计输出，输出 schema 的 `IMPLEMENTED/EXECUTED/EVALUABLE` 仍为 false；冻结前须实现 V4 专属保留清单和共享目标复数响应提取 schema。仅作静态源码检查，没有运行 Production/CUDA。
- **磁盘复核：** 当前 worktree 约4.8 GiB、项目目录约5.3 GiB，文件系统约剩13 GiB。最大的 V3.2 compact archives、V2 唯一失败现场、V3.3 和 S1e 材料都被当前契约或历史 cleanup ledger 引用；五个旧 scratch manifest 均记录真实运行（`completed_with_gaps`），无可证安全的高占用重复物。本轮未删除数据，维持低于20 GiB最终上限。
- **交付入口：** [V4契约草案](phase_r/R22/31_v4_causal_output_complete_confirmatory_contract_draft_20261113.md)、[机器设计](phase_r/R22/config/r22_v4_causal_output_complete_confirmatory_draft_20261113.json)、[ChatGPT独立审查请求](phase_r/R22/CHATGPT_REVIEW_REQUEST_V4_CONTRACT_DRAFT_20261113.md)。

## 2026-11-23｜R22-V4 预检补充：尺寸 pilot `BLOCKED`

- **身份与研究总纲：** 承接 `D-2026-11-23-R22-V4-CPU-INTEGRATION-CLOSURE`；当前审计基线 `7a35435d39959e9f7191df4014009072ab6308ea`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未改。
- **seed 核查：** 本机 V3.2 `case_audit.csv` 的288个完成 case使用12个 seed（1932001–1932012）；1933001–1933030是设计保留的Confirmatory集合，未用于已完成V3.2 Screening；V3.2 H0已用1935001–1935030，与V4 H0候选1936001–1936030分离。候选pilot seed 1937001在此次新增提案之前的本机R22 case identity/manifest/path中未发现；全项目、所有Git历史及外部归档的最终registry审计仍未完成，故该seed尚未全局批准。
- **统计门：** V4主定位MDE、检测覆盖率非劣界值仍为空；不能用V3.3 full-case batch筛选差值推导，也无法确认30-seed设计功效。`M1−Huber`仍是无独立MDE时仅作描述的次要比较。
- **资源/行动：** 单个+4 ns case输入和校正数组未压缩下界约8.25 GiB；本次检查的项目卷可用约8.5 GiB、`/tmp`可用约7.3 GiB，均未覆盖额外Production/CSI输出、归档与raw并存或系统余量。未运行CUDA；只提出专用卷上的单case完整输出尺寸pilot配置/命令，仍需统计门、全局seed审计、源码/二进制冻结和用户另行授权。
- **裁决与保留：** 当前 `BLOCKED`；不修改研究总纲、确认性阈值或算法，不启动矩阵/AI。没有删除仍被报告、决策或归档索引引用的历史数据；最终项目空间仍低于20 GiB。详见[R22-V4预检审计](phase_r/R22/36_v4_preflight_audit_and_cuda_pilot_proposal_20261123.md)、[seed审计](phase_r/R22/evidence/v4_integration_closure_20261123/seed_registry_audit.json)和[尺寸pilot配置](phase_r/R22/config/r22_v4_size_pilot_draft_20261123.json)。

## 2026-11-23｜R22-V4 交付后磁盘复测

- 提交/推送后的单独复测显示工作树约4.8 GiB、项目目录约5.3 GiB；项目卷可用空间约6.1 GiB，`/tmp`约7.3 GiB。预检早些时候项目卷约8.5 GiB可用；下降原因未确认，不归因于本次报告/配置文件。本次没有删除用户数据、历史结果或失败现场。空间比8.25 GiB raw-input下界更紧，pilot保持`BLOCKED`。


## 2026-11-23｜R22-V4 P0 Native CUDA 单 case pilot 完成；确认矩阵仍未冻结

- **决策编号与身份：** D-2026-11-23-R22-V4-P0-NATIVE-CUDA-PILOT。执行源码 commit 715639c8e9aad7359eb1a5058f9238c0d51f99a1；seed1937003；设计 SHA-256 f9de67eab44c10e7f076e3852f76a216991fba29dbb7a9e1113f1021e4559954；Stage2/Production binary SHA 与归档 SHA 见[执行报告](phase_r/R22/38_v4_p0_native_cuda_execution_20261123.md)及[机器证据](phase_r/R22/evidence/v4_native_cuda_pilot_20261123/README.md)。研究总纲 blob e637e3769bde7814298ff012d0f42301884e2985 未修改。
- **用户授权边界：** 仅一个 target-present Native CUDA P0 工程 case、完整输出、archive-pending 续跑、归档核验、raw 清理及报告推送。没有授权 240-case 确认矩阵或 AI。GPU 当时被外部训练进程占用；该进程没有被终止或修改。
- **问题与结果：** 连续面积杂波真实注入：1,300 packets、6,508,782 samples、测得平均功率0.0227655、lag-1相关0.979993。Stage2六次、Production18/18分支成功；M1/Huber周期估计均10/10可用且无fallback；90,000条CSI_AFTER目标ROI复数行全部有限。归档SHA/CRC/422个必需成员通过，随后只清理本 pilot raw。归档finalize首次因本地case label与外层run label不一致而失败；修复external scene identity比对后，同一输出根断点续跑只验证归档，未重跑CUDA。修复新增回归覆盖alias接受和冲突拒绝；全部11个R22测试文件共139项通过。
- **关键任务观察：** 固定单 seed、+4ns、2.5m/s、20dB、20目标条件下，A0/PK/M1/Fixed/Huber命中为140/200、140/200、140/200、142/200、142/200；Current为26/200。仅为单场景工程观察，不是独立 seed 统计，PERFORMANCE_VERIFIED=false。OFF角色不是独立H0，经验Pfa不可评价。
- **阶段裁决：** PILOT_PASS（工程运行与证据链），IMPLEMENTED/EXECUTED/EVALUABLE=true，PERFORMANCE_VERIFIED=false。长期研究方向CONTINUE，不据此宣称算法创新或AI必要性。
- **待决与停止条件：** V4仍DRAFT_NOT_FROZEN；定位MDE、检测覆盖非劣界值及航迹保护界值未确定，240-case设计的功效与TB级归档存储方案需审查。单case授权不覆盖矩阵；不自动启动CUDA矩阵、AI、Router或其他新实验。
- **下一项优先工作：** 将固定审查 commit 对应的总纲、动态状态、决策日志、本次报告和紧凑证据交由ChatGPT双层独立审查；之后由用户讨论工程阈值和资源方案，再决定是否冻结/另行授权。
- **30-seed统计敏感性补充：** 使用V3.3筛选切片的12个seed-level方差作条件性t(29)规划：M1−Fixed位置MDE的名义80%功效点约2.54 m，覆盖率非劣margin约0.262 pp；候选值与功效表见[冻结准备度报告](phase_r/R22/40_v4_confirmatory_freeze_readiness_20261123.md)。历史估计器为十周期batch、V4为因果prefix，因此不得将该计算解释为V4确认功效；工程MDE、非劣margin和航迹界值仍待用户/需求方决定，未修改设计阈值。
- **交付后资源与测试复核：** 完整项目目录实测18.68 GB（17.39 GiB），低于20 GB上限；本pilot raw文件为0，13.04 GB完整ZIP保留作高价值审计。补充H0/授权范围回归后，R12/R21/R22指定CPU测试集193项通过；未运行GPU或确认矩阵。
- **证据入口：** [P0预检](phase_r/R22/37_v4_p0_preflight_and_authorization_20261123.md)、[执行报告](phase_r/R22/38_v4_p0_native_cuda_execution_20261123.md)、[科研评估](phase_r/R22/39_v4_p0_preliminary_research_assessment_20261123.md)、[冻结准备度](phase_r/R22/40_v4_confirmatory_freeze_readiness_20261123.md)及[机器证据导航](phase_r/R22/evidence/v4_native_cuda_pilot_20261123/README.md)和[ChatGPT审查请求](phase_r/R22/CHATGPT_REVIEW_REQUEST_V4_P0_PILOT_20261123.md)。

## 2026-11-23｜R22-V4 P0 离线独立重分析与冻结候选

- **决策编号与身份：** `D-2026-11-23-R22-V4-P0-FREEZE-READINESS`。P0 执行源码 commit `715639c8e9aad7359eb1a5058f9238c0d51f99a1`；离线分析基线 `f84a3607a5b10c4f0a79dacb9d389f60e87abd06`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未改。P0 ZIP SHA-256 `0974e1dfd1467cdd2bdced856e8c673d40c8966a53ab05261d0c5db2d99c4b02`，本次独立重算 SHA 和必要成员，复用既有完整 CRC 验证记录。
- **本次工作边界：** 直接读取本地 P0 ZIP 和版本化历史 V3.3 机会表，重算任务指标、轨迹 lineage、CFAR 分母、目标 ROI 响应、历史 seed 敏感度和 V4 源码资源展开。未运行 Stage2、Production、CUDA 矩阵或 AI；未修改算法、实验参数和研究总纲。
- **关键证据：** P0 面积杂波为1,300 packets/6,508,782 samples；单 seed 当前时延条件命中26/200，Known与A0均140/200，M1为140/200、Fixed/Huber为142/200。M1相对Fixed的135个共同成功机会定位RMSE低12.500m，但自身命中覆盖少1pp；这些不能外推统计显著性。18/18分支的payload→TrackManager→Detection及测量来源核验无违规，6/6 ON轨迹汇总与归档评价一致。定位速度指标无有效机会，独立H0和经验Pfa未评估。
- **统计与资源：** V3.3旧batch结果12 seed只用于敏感度：名义80% MDE约2.539m、检测覆盖NI margin约0.262pp，不能当作V4 causal-prefix确认功效或工程阈值。源码设计展开为240 case/1,470注册槽位/2,520 Production calls；P0必要422个成员在全量ZIP内的压缩数据合计17.071MB，240份按该值估算4.097GB、加25%约5.121GB；该估算尚未实测compact ZIP开销或H0/0 ns schema。完整P0 ZIP 13.037GB保留至独立审查。用户定义20GB为最终审查清理后的上限；运行中间数据可超过，不将20GB当作运行期硬门。
- **裁决：** 继续真实未知物理状态及其任务影响的确认性审查，但当前V4保持 `DRAFT_NOT_FROZEN`。未知误差在该单场景有明显且可由Known恢复的任务空间，盲估计跨seed效应仍未确认；低速/复杂杂波方向证据不足；`AI_ENTRY_GATE=FAIL`。
- **下一步：** 先审查41–46号报告与冻结候选，用户/工程需求方决定定位MDE、覆盖非劣、航迹保护和H0边界，并完成seed registry/schema门。没有用户另行授权，不运行尺寸pilot或确认矩阵。ChatGPT审查后按清理台账移除仅为复现保留的13GB P0全量ZIP和可再生中间数据，保留高价值报告、配置、manifest、统计表、图及代表性审计记录。
- **交付入口：** [R22-V4导航](phase_r/R22/README.md)、[41 P0离线重分析](phase_r/R22/41_v4_p0_independent_evidence_reanalysis_20261123.md)、[45冻结候选](phase_r/R22/45_v4_confirmatory_freeze_candidate_20261123.md)、[46方向裁决](phase_r/R22/46_v4_next_stage_research_decision_20261123.md)。

## 2026-11-26｜R22-V4 Phase H Task 4：最终空间与外部卷写入性预检

- **记录编号与身份：** `D-2026-11-26-R22-V4-PHASE-H-STORAGE-PREFLIGHT`；总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未改。
- **实际测量：** 项目根 allocated bytes 为18,709,356,544，距20,000,000,000上限余1,290,643,456；项目卷可用17,404,518,400 bytes，`/tmp`可用7,989,223,424 bytes。另一卷 `/dev/sda1` 可用94,103,289,856 bytes，但挂载为`ro`，当前用户无写权限。
- **资源裁决：** 该外部卷不能用于迁移或 pilot 写出，未尝试改挂载。只有用户指定的独立可写目标可供后续容量核验；完整 P0 ZIP不得在未获批准前移动或删除。缺失schema的 size pilot需用户单独批准并先解决可写工作空间。详见[资源报告55](phase_r/R22/55_v4_phase_h_resource_and_execution_report.md)和[机器资源对照](phase_r/R22/evidence/v4_phase_h/archive_profile_comparison.json)。

## 2026-11-26｜R22-V4 Phase H Task 3.1：compact 不能代表完整归档容量

- **记录编号与身份：** `D-2026-11-26-R22-V4-PHASE-H-ARCHIVE-PROFILE-AUDIT`；分支 `codex/unknown-system-error-next-stage`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未改。直接读取本机 seed1937003、2.5 m/s、20 dB、+4 ns、20目标、10周期 P0 ZIP 的 central directory 与内嵌 manifest；未展开完整数据，未重算13 GB ZIP外层SHA。
- **关键证据：** 完整 ZIP 为13,037,254,578 bytes，profile `r22_v4_output_complete`，manifest 记录4,461个保留普通文件、1,116条排除路径和180条symlink；独立compact为17,603,158 bytes，430个数据成员。两者422个V4必需成员集合完全相同，但完整profile另有4,031个普通文件（15,378,127,720 bytes未压缩）和180条symlink。compact是离线复算子集，不能作为完整profile预算。机器证据见[profile对照](phase_r/R22/evidence/v4_phase_h/archive_profile_comparison.json)及[资源报告55](phase_r/R22/55_v4_phase_h_resource_and_execution_report.md)。
- **决策与边界：** 当前13.037 GB只实测target-present +4 ns工程P0；0 ns、H0 +4 ns、H0 0 ns完整归档均`NOT_MEASURED`。不以17.6 MB外推矩阵容量；缺失schema pilot待用户授权，唯一原ZIP迁移待用户给出精确路径。未运行CUDA/Stage2/Production，未删除或移动数据；正式矩阵仍`NOT_AUTHORIZED`。此条只更新资源证据，不批准统计阈值、不改变研究方向，也不修改研究总纲。

## 2026-11-26｜R22-V4 Phase H 持续执行：统计/seed 闭合与 size-pilot 资源暂停

- **记录编号与身份：** `D-2026-11-26-R22-V4-PHASE-H-CONTINUOUS-EXECUTION`；执行基线 `5328fa3a51efc44f311d8fd7d28ddbcf2ade0b7e`；研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **参数裁决：** 按用户一次性批准固定 Scheme A、定位 MDE 3 m、每速度共同成功支持≥10、检测覆盖非劣界1 pp、confirmed-track coverage仅作描述性完整报告、target-present/H0各30 seeds、位置seed-cluster studentized bootstrap-t（10,000次、PCG64、seed 22029）、检测与航迹覆盖差paired-t，以及缺失值fail-closed。H0两端点使用完整30 seed集合的单侧95% exact上界且必须严格<10%；0事件上界9.503%，1事件上界14.860%，所以每个端点均需零事件。
- **Seed身份：** 本地可达目录审计检查48,698个普通文件、418个ZIP及3,697个嵌入身份元数据，没有发现新pilot或确认性候选与已检查身份冲突。registry规范化内容哈希（排除其自引用哈希字段）为`ec73bb776882a25cde4250d0092fec24157b7d38aaea6961729a909f1826abfd`。外部/离线registry、GitHub Actions artifacts、LFS、无关仓库及外部盘不可见；不声称全局唯一。pilot seed 1937004/1937005与确认 cohort分离，旧1937001–1937003不复用。
- **CPU与执行器：** 当前确认性设计dry-run展开240 case/120 paired batch，返回`NOT_AUTHORIZED`；不触发任何case。R22 size-pilot runner新增历史完整输出P0峰值+reserve的逐case磁盘门：容量不足写入`PAUSED_RESOURCE_GATE`并保留manifest，可在空间恢复后`--resume`重新核验；size pilot同时强制提供完整归档输出根。受影响5个测试文件共120项通过。
- **资源裁决：** 唯一已测完整输出P0归档13,037,254,578 bytes，历史case峰值消耗29,821,104,128 bytes，保留余量10,737,418,240 bytes；逐case保守预检需每个输出文件系统至少40,558,522,368 bytes可用。最终复测时项目ext4可用12,116,500,480 bytes，`/tmp`可用7,991,930,880 bytes；两者独立，不能当成单一文件系统预算。外接卷可用90,118,549,504 bytes但只读。PGRCC根目录当时已用18,631,958,528 bytes，仍低于20,000,000,000-byte最终上限。资源详情见[机器预检](phase_r/R22/evidence/v4_phase_h/resource_preflight_20261126.json)。
- **阶段状态：** 三类size pilot虽已获批准，因实际容量预检不足而在首case前暂停，`EXECUTED=false`、`EVALUABLE=false`、`PERFORMANCE_VERIFIED=false`；无新Stage2、Production、CUDA结果。正式确认矩阵仍未获授权，设计保持`DRAFT_NOT_FROZEN`。只暂停依赖工作空间的pilot，其他统计、seed、执行器和文档任务继续；整体状态`PARTIALLY_BLOCKED`。参见[Phase H报告56](phase_r/R22/56_v4_phase_h_continuous_execution_20261126.md)。
- **后续：** 真实schema大小、全三case资源预算及Native CUDA输出核验仍待pilot。按本次P0峰值代理，若三份完整归档在同一位置保留直至整组验收，约需66.63 GB峰值可用空间；提供≥70,000,000,000 bytes的本地可写目录可留出余量。此为容量规划代理，不是三个缺失schema的实测。无需迁移P0原ZIP，不对外接只读卷改挂载，不启动确认矩阵或AI。

## 2026-11-26｜R22-V4 Phase H Task 3.2：历史归档兼容性与本地流式存储复核

- **记录编号与身份：** `D-2026-11-26-R22-V4-PHASE-H-ARCHIVE-COMPATIBILITY`；扫描源提交`d0e8848530c38af84ed1d6692ec71383133e5511`；研究总纲blob `e637e3769bde7814298ff012d0f42301884e2985`未变。
- **历史归档审计：** 对本地outputs与R22记录下397个ZIP作只读清单/profile检查；387个有可读根manifest、10个没有、无manifest读取错误。只有已测target-present +4 ns P0属于V4完整输出profile；145个旧V3.2 target-present 0 ns候选和62个seed1935 H0工程归档均缺少V4要求的完整输出成员，不能替代三个schema size pilot。未重验397个ZIP的CRC/成员SHA，也未展开完整数据；结论仅限profile与可用成员。
- **资源复测：** 项目根allocated 18,632,269,824 bytes，低于20,000,000,000-byte上限；ext4剩余17,161,711,616 bytes，`/tmp`剩余7,971,377,152 bytes，均低于40,558,522,368-byte单文件系统保守门。P0原ZIP保留，未移动或删除；没有使用Google Drive。
- **归档实现评估：** 当前V4 archiver先将full-profile ZIP写为完整临时文件，校验CRC、成员集合和内容SHA后才允许清理源目录。把源文件边归档边删除需要新的可恢复逐成员事务与身份校验；当前代码没有该恢复协议。本轮未更改实现，因此pilot继续停在首case前，等待安全可写容量方案。
- **状态：** `PARTIALLY_BLOCKED`仅适用于size pilot及依赖实测尺寸的冻结步骤；其他设计和审计工作继续。机器记录见[归档兼容性JSON](phase_r/R22/evidence/v4_phase_h/historical_archive_compatibility_20261126.json)和[持续执行报告56](phase_r/R22/56_v4_phase_h_continuous_execution_20261126.md)。

## 2026-12-04｜R22-V4 Phase I 240-case Native CUDA 确认矩阵结果

- **决策编号与固定设计：** `D-2026-12-04-R22-V4-PHASE-I-RESULTS`。研究总纲 blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。冻结设计 SHA-256 `5f3cfa00f0409ea0129fea24b799bab8b6648cad2790d3accfe0c9399fb68455`；registry文件 SHA-256 `aec071c3ad592d5c1825cad086c94ad71d20c70578b43107443c963545448d02`；seed registry规范化SHA-256 `ec73bb776882a25cde4250d0092fec24157b7d38aaea6961729a909f1826abfd`。Stage2/Production binary SHA-256分别为`47fa5ec34ca15cdc4edeb35226eefa941a78ee344aa2311e5e7984c811dcb40f`和`adef89d1d3776864a5cddf36eacdd852eff495ae33cdf989642eef7eb4d7f78e`。
- **执行与可评价性：** Native CUDA执行180个target-present case和60个独立H0 case，240/240状态`EVALUATED`；240份compact archive/receipt均通过身份、SHA/CRC及冻结评价检查。Stage2连续面积地杂波gate 240/240通过，每例1,300 packets、6,508,782 samples。统计分析状态`EVALUABLE_ARCHIVE_SET`，分析器未运行CUDA。
- **目标存在主要终点：** M1 causal-prefix相对Fixed D3的位置差−18.7379628823 m，95% seed-cluster studentized bootstrap-t CI `[−20.3438319921, −17.2452041478]` m，通过3 m MDE筛选门。检测覆盖差−0.322222 pp，95% paired-t CI `[−0.520332, −0.124112]` pp，通过−1 pp非劣门。该结论限于冻结仿真/场景和endpoint，不等于整体GMTI工作点改善。
- **独立H0：** 六个方法/条件的假Detection seed事件率及假确认航迹seed事件率均为30/30；单侧exact 95%上界均1.000，冻结严格<10%门全部失败。该H0只覆盖单beam指定十周期，不是全系统Pfa估计。故阶段整体仍`PERFORMANCE_VERIFIED=false`，不得判定综合筛选通过。
- **源码/数据边界：** case执行commit分布为`f7f189171f5ab1aaeecc010bf565c4aef75a60c1` 100例、`72291e38bdea795b940f4a14c633d5b15c2a484a` 139例、`f94dc43038763809413c25c885be0a99146fd9f8` 1例。239例的17项per-case源码哈希与冻结registry一致；唯一差异是H0 seed1936001、0 ns的`r22_compact_archive.py`。三个编排源码未逐case写入source map。完整240个compact archive留在本机未上传GitHub；远端ChatGPT不得声称已读取本机二进制归档或原始IQ。
- **科研裁决：** 结果对M1位置精度提供了冻结门内的正向筛选证据，但共同检测覆盖略低且通过非劣门；所有方法H0假警与假确认航迹门失败，使总体工作点不通过。建议先审查检测→cluster→TrackManager的假警链，再由用户决定是否开展限定诊断；本阶段不追加CUDA、不启动AI，`AI_ENTRY_GATE=FAIL`。
- **存储清理：** 删除四组低价值旧路径/冒烟结果、六个pytest缓存及非运行时构建中间文件，保留实际Stage2/Production二进制、P0、V3.2历史归档和全部V4归档。回收约67,063,808 bytes；项目allocated size为19,502,084,096 bytes，低于20,000,000,000 bytes。详情见[结果报告59](phase_r/R22/59_v4_phase_i_240_case_results_20261204.md)、[执行审计](phase_r/R22/evidence/v4_phase_i/phase_i_final_execution_audit_20261204.json)、[统计结果](phase_r/R22/evidence/v4_phase_i/analysis_final/r22_v4_confirmatory_analysis.json)及[清理台账](phase_r/R22/evidence/v4_phase_i/phase_i_storage_cleanup_20261204.json)。

## 2026-12-07｜R23 密云实测通道幅相与时延筛查

- **决策编号与身份：** `D-2026-12-07-R23-REAL-DATA-CHANNEL-SCREEN`；执行启动时PGRCC HEAD `7823e2c49b4cb886d2e8066ac14abb5f1150bbec`；研究总纲blob `e637e3769bde7814298ff012d0f42301884e2985` 未修改。
- **范围：** Native CUDA单波位、256 PRT诊断一次；四组真实记录各读取首个512 MiB分片，共2 GiB/125个分片，并只保留文件清单与首分片哈希。原始IQ未复制、未上传。没有修改7kg生产算法或原配置；临时XML只启用无参考诊断。
- **真实时延筛查：** 56个波位块的C1/C2 D1、D2、D3中位数分别为0.397、0.388、0.393 ns；三者的P10–P90范围约−0.53至1.90 ns，56/56样本`R²<0.5`。C1/C2互相关中位有效时延0.521 ns。上述估计源于相同场景回波，缺少硬件真值，不能据此称某方法更准、进行方法排名，或认定0.39 ns为真实硬件时延。M1仿真分数延迟模型未在实测系统上验证。
- **Production诊断：** `ctdr_static_residual` 输出相对相位−2.781 rad、`|C1/C2|=0.701`、coherence 0.962、RMSE 0.281 rad；`reference_valid=false`、`applied=false`，没有估计通道时延，也未应用校正。单波位CSI功率下降只作杂波/噪声处理诊断，无目标真值，不解释为任务收益。
- **评价边界：** 7kg目录无Git身份，runtime报告`git_commit=unknown`；二进制与源码哈希已记录，但编译对应关系`NOT_VERIFIED`。`PERFORMANCE_VERIFIED=false`。
- **方向建议：** 当前不判定D1/D2/D3/M1优劣，不启动AI。下一步优先确认实际通道映射和几何，建立独立宽带参考（内部耦合/已知注入信号或测量过的校准目标），再对频响/群时延作留出验证。详见[R23实测简报](phase_r/R23/R23_REAL_DATA_CHANNEL_CALIBRATION_REPORT.md)、[执行manifest](phase_r/R23/R23_EXECUTION_MANIFEST.json)及[ChatGPT审查请求](phase_r/R23/CHATGPT_REVIEW_REQUEST.md)。

## 2026-12-07｜R23 全分片描述性扫描扩展

- **研究总纲身份：** blob `e637e3769bde7814298ff012d0f42301884e2985`，正文未修改。
- **执行范围：** 对四组密云记录全部125个`.dat`分片顺序读取、协议校验并逐文件计算SHA-256，共66,412,609,536 bytes、505,698个完整PRT；扫描耗时4,060.1秒，无PRT计数跳变。原始IQ未复制到仓库或审查包。扫描器执行时PGRCC HEAD及分析源码身份记录于R23全扫描manifest。
- **选定分析样本：** 仅对预定周期索引中实际存在的完整波位位置2–15计算时延/幅度，得238个`capture × complete wave block`观测；四组为56、56、70、56。组内周期和波位相关，不作为独立seed或确认性重复。
- **描述结果：** C1/C2 D1/D2/D3有效时延中位数分别0.387、0.398、0.396 ns，D3 P10–P90为−0.959至1.577 ns，中位`R²=0.085`，228/238个拟合`R²<0.5`；16×互相关中位数0.521 ns。全量RMS(C2)/RMS(C1)中位数1.334，RMS(C4)/RMS(C1)为0.825，所选块C3均为零。这些均为同一现场回波的描述统计，不构成真实硬件时延准确度或估计器排名。
- **裁决：** 全量扫描将数据完整性审计从4个首分片扩展到全部125个分片，并扩大场景描述样本；没有新增独立时延真值或留出复频响，因此阶段仍为`DESCRIPTIVE_EVIDENCE_EXPANDED / PERFORMANCE_NOT_VERIFIED`。不得将通道差异的存在等同于已识别的硬件时延。
- **后续：** 先闭合实际通道映射/基线，并建立可追溯独立宽带参考；在事先划分的留出数据上评价误差后，再讨论估计器比较。当前不修改生产算法、不开展新CUDA矩阵、不启动AI。详见[R23全报告](phase_r/R23/R23_FULL_STUDY_REPORT.md)、[简报](phase_r/R23/R23_REAL_DATA_CHANNEL_CALIBRATION_REPORT.md)和[`full_capture_scan`机器证据](phase_r/R23/evidence/raw_screen/full_capture_scan/)。
