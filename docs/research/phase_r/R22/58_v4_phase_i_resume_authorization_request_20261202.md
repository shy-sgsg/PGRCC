# R22-V4 Phase I 剩余矩阵恢复执行授权请求

**状态：等待用户对本请求作出一次明确批准。** 本文件是执行决策材料，不是授权记录；不包含虚构的批准人、批准时间或授权 SHA。收到明确批准后，执行前仍须完成 checkpoint 授权身份换绑、归档复核、GPU 与磁盘即时门控。任一门失败则暂停在首个新 case 之前。

## 请求的决定

请批准在现有 Native CUDA 输出根上，以断点续跑方式执行**且仅执行当前 checkpoint 中状态为 `PLANNED` 的100个 case**：50个配对 batch，覆盖 target-present 条件下 0 ns 与 +4 ns 各50例。已完成的140例不重跑，不扩大矩阵、不更改设计、seed、方法、质量门或统计规则。

剩余 case 的精确身份由冻结 registry 中 `PLANNED` 的100个 case 构成：

- 有序 case ID 清单 SHA-256（UTF-8，每个 ID 后一个换行）：`0f96ad6bbb6642e5822481e3d943980ac3d89ed42a4b0f5ea8a74a79ac10159b`
- 有序 batch ID 清单 SHA-256（UTF-8，每个 ID 后一个换行）：`823c30ba0cb46d6ae3542bbab3164cfbaf0a20522c6818be1100ddf2d6241e66`
- 该授权不包括任何 H0 case；冻结的60个独立 H0 case 已完成。

**可直接回复：**“批准按 R22-V4 Phase I 授权请求执行剩余100个 case。”

## 固定研究与执行身份

| 项目 | 固定身份 |
|---|---|
| 仓库 / 分支 | `shy-sgsg/PGRCC` / `codex/unknown-system-error-next-stage` |
| 继续基线 | `5328fa3a51efc44f311d8fd7d28ddbcf2ade0b7e` |
| 本次请求所依据的当前提交 | `72291e38bdea795b940f4a14c633d5b15c2a484a` |
| 冻结设计 SHA-256 | `5f3cfa00f0409ea0129fea24b799bab8b6648cad2790d3accfe0c9399fb68455` |
| case registry SHA-256 | `2879b4c4a5a14d537ee832ab2b787a06031e7a9d4bc070fafa94ede03868303b` |
| 本地 seed registry 规范化 SHA-256 | `ec73bb776882a25cde4250d0092fec24157b7d38aaea6961729a909f1826abfd` |
| runtime source identity SHA-256 | `a882bb3e0685e171e9afd9bd6e401de65726ec2e03b6d1c023411ef8f063ec2f` |
| Stage2 binary SHA-256 | `47fa5ec34ca15cdc4edeb35226eefa941a78ee344aa2311e5e7984c811dcb40f` |
| Production binary SHA-256 | `adef89d1d3776864a5cddf36eacdd852eff495ae33cdf989642eef7eb4d7f78e` |
| 输出根 | `outputs/r22_v4_confirmatory_phase_i_20261130_attempt_002` |
| 当前执行状态 | checkpoint=`PAUSED_USER_AUTHORIZATION_REQUIRED`；140/240 `EVALUATED`，100/240 `PLANNED`；无活动矩阵进程 |

当前源码文件逐项 SHA 与冻结 registry 的 runtime source identity 一致。旧授权文件记录的执行提交是 `f94dc43038763809413c25c885be0a99146fd9f8`，它是历史授权，不作为本次批准；本请求明确以当前提交和上表 runtime source identity 重新建立授权身份。

Seed 冲突检查只覆盖当前本地可访问的 registry、仓库记录和归档清单；未提供的外部或离线 registry 未核验。因此本地规范化哈希表示“已检查本地范围内未发现冲突”，不构成全局唯一性证明。实验开始后不得因观察结果而更换 seed。

## 冻结实验和统计合同

- 总矩阵：240个 case、120个配对 batch；30个 target-present seed、30个独立 H0 seed。已完成部分为全部60个 H0 case 加80个 target-present case；剩余部分为100个 target-present case。
- 采用已批准筛选参数：Scheme A；定位 MDE 3 m；每个速度至少10个共同成功支持；检测覆盖率非劣界值1.0个百分点；正确确认航迹覆盖 `DESCRIPTIVE_ONLY` 并完整报告。
- 位置区间使用报告54定义的 seed-cluster studentized bootstrap-t；检测及航迹覆盖差使用 paired t；保留原缺失数据处理和统计 fail-closed 规则。
- H0 两个 seed 级事件率的单侧95% exact 上界均须严格小于10%。不把十个周期、目标机会或 CUT 数当作独立 seed，也不把结果解释为全系统 Pfa。
- AI training 关闭；不改变研究总纲、算法路线或任何冻结门槛。

统计合同、分析器和执行器的定向 CPU 检查共86项通过。这只验证实现和合同一致性，不是本矩阵的 CUDA 性能证据，也不构成 Pd/Pfa 或定位结论。

## 已执行资源 pilot 与磁盘预算

三种此前缺失的 schema 已完成真实 Native CUDA size pilot。以下归档大小是实际 pilot 记录；compact 与 receipt 已按 SHA/CRC 核验：

| Pilot schema | 原始数据 | 完整归档 payload | compact + gzip receipt 保留值 |
|---|---:|---:|---:|
| target-present 0 ns | 5,660,167,704 B | 3,412,294,746 B | 3,852,669 B |
| H0 0 ns | 5,159,540,309 B | 2,925,687,241 B | 428,428 B |
| H0 +4 ns | 23,079,822,542 B | 10,242,105,938 B | 2,255,376 B |

target-present +4 ns 尚无独立 V4 完整归档 pilot：保留预算采用已核验 P0 compact 体积，并将 gzip receipt 记为每例800,000 B的保守估计；该 receipt 数不是实测值。剩余100例的 compact+receipt 上界为1,112,791,350 B；另加25%空间余量278,197,838 B。

| 项目 | 当前测量 / 预测 |
|---|---:|
| 整个项目文件夹当前 allocated size（`/home/shy/AIR/SAR+AI/project/PGRCC`） | 18,413,490,176 B |
| 活动 worktree allocated size（其子目录） | 17,840,050,176 B |
| 剩余100例 compact+receipt 上界 | 1,112,791,350 B |
| 额外25%余量 | 278,197,838 B |
| 完成后的整个项目文件夹预测 | **19,804,479,364 B** |
| 最终保留上限 | 20,000,000,000 B |
| 预测余量 | **195,520,636 B** |
| 当前项目文件系统可用空间 | 49,962,102,784 B |
| 冻结执行器最低 free-space 门 | 43,162,945,556 B |
| 当前高于该门的空间 | 6,799,157,228 B |

整个项目文件夹预测仍低于20,000,000,000 B，但仅有约0.196 GB余量；25% case 保留余量已计入，最终报告等小型交付物预计落在该余量内，仍须在完成后实测。空间余量不足以替代逐 case 资源门：执行器仍须在每例开始前复查文件系统空间、10 GiB reserve 和最终项目 cap。任一条件不足即在新 case 启动前暂停；禁止删除 P0 唯一完整 ZIP、真值、失败审查证据、完整 manifest 或不可再生历史记录来追求通过。

资源证据文件为 [resource_budget_20261130_attempt_003.json](evidence/v4_phase_i/resource_budget_20261130_attempt_003.json)，SHA-256 为 `89b497362f07ec88f1f53c164d9d79902f0a9347ed40a4dda8dd1eeed7dc0d77`。唯一 P0 原始 ZIP 与已验证 compact 保留；不依赖外部只读卷或云盘。

## GPU、时间与失败恢复

2026-12-02 17:11:58 +08:00 的只读快照：RTX 3050 Laptop，UUID `GPU-a424cfba-0a51-fa83-c922-973306e571a5`，总显存4096 MiB、已用1591 MiB，GPU利用率21%、P8、52°C；所见计算进程为桌面进程。该快照会过时，必须在授权后、正式 resume 前重新读取；GPU UUID、显存/设备可用性不满足冻结运行条件时不启动 case。

按已完成80个 target-present case 的 runner 和归档时间估计，剩余100例约需46.2小时；加25%计划余量约57.7小时。此为经验估计，受 GPU 外部负载、归档与磁盘速度影响，不是时限保证。

恢复方案：授权只列出上述100个 `PLANNED` case 和50个对应 batch；先备份当前 checkpoint，记录原 case-state map SHA，并追加独立的 `RESUME_IDENTITY_REBIND` 记录，再把 checkpoint 授权身份换绑到本次批准记录。换绑不得改变 case 状态、case identity、既有归档或评估结果。随后必须调用执行器的 `--resume` 校验冻结 registry 和已有归档；失败即停止，不启动新 case。执行期间保留 checkpoint、完整 case manifest、日志、compact 与 gzip receipt；只有完整分片归档、compact 成员 SHA/CRC 及 receipt 均验证后才清除该 case 可再生 raw attempt。中断后从 checkpoint 续跑，已验证 case 跳过，不改变 seed 或重跑已完成 case。

此前一次恢复已有同类审计记录 [`phase_i_resume_rebind_attempt_003.json`](evidence/v4_phase_i/phase_i_resume_rebind_attempt_003.json)。本次 rebind 记录必须使用新的批准 ID 和当前 case-state map 摘要，不覆盖该历史记录。

## 主要科研风险与解释边界

1. 本实验是冻结仿真与单一 beam 条件下的方向筛选；即使统计门通过，也不能直接外推到真实飞行平台或完整扫描系统。
2. 目标 present 和 H0 各30个 seed；H0 exact 上界及位置/覆盖区间可能不能达到筛选标准。失败或 `NOT_EVALUABLE` 必须按冻结规则报告，不得补 seed、降门槛或改统计方法。
3. 外部 seed registry 未提供；本地核验无法证明全局唯一。
4. 当前磁盘投影距离20 GB上限约0.196 GB，target-present +4 ns receipt 采用保守模型；执行器必须动态 fail-closed，不能把静态预测当作容量保证。
5. GPU 快照反映当时可用性，不保证持续性能；长时间运行可能受到外部负载影响。时间估计不构成结果质量依据。

## 批准后执行边界

收到上方所述明确批准后，按当前提交准备本次新的授权记录，并在任何新 case 启动前完成 checkpoint 身份换绑、归档校验、GPU 快照复查及磁盘逐例门控。获批范围仅是剩余100例 Native CUDA 矩阵；不包括变更冻结实验、训练 AI、修改 `RESEARCH_MASTER_PLAN.md`、清除受保护数据或启动其他科研方向。

完成全部矩阵后再运行冻结分析器，形成最终科研报告、固定 commit 的 ChatGPT 审查请求及清理台账；复核研究总纲 blob 不变、最终项目树不超过20,000,000,000 B，再提交阶段结果。
