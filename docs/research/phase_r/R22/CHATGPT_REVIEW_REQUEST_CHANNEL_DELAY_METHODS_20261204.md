# PGRCC 通道时延估计方法简报：ChatGPT 独立审查与细化请求

## 固定审查身份

- 仓库：`https://github.com/shy-sgsg/PGRCC`
- 分支：`codex/unknown-system-error-next-stage`
- **科研报告固定快照 commit：** `d143371f90178e93f227281acba4f3b966de35ae`
- **审查报告：** [`60_channel_delay_methods_summary_20261204.md`](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/phase_r/R22/60_channel_delay_methods_summary_20261204.md)
- 研究总纲 blob：`e637e3769bde7814298ff012d0f42301884e2985`
- Phase I 完整结果报告：[`59_v4_phase_i_240_case_results_20261204.md`](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/phase_r/R22/59_v4_phase_i_240_case_results_20261204.md)

> **请首先读取本次 Git 提交对应版本的 `docs/research/RESEARCH_MASTER_PLAN.md`，完整理解 PGRCC 的研究主题、总体研究目标、核心科学问题、研究内容、总体研究思路与长期技术路线，然后结合这些内容审查本阶段的代码、实验、数据和科研结论。不能只评价阶段任务是否完成，还必须判断本阶段是否推动了整个 GMTI 研究目标，以及当前研究方向是否需要调整。**

所有 GitHub 文件必须从固定快照 commit `d143371f90178e93f227281acba4f3b966de35ae` 读取。请按以下顺序：

1. [研究总纲](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/RESEARCH_MASTER_PLAN.md)
2. [动态研究状态](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/RESEARCH_STATUS.md)
3. [研究决策日志](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/RESEARCH_DECISION_LOG.md)
4. [ChatGPT 审查规范](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/CHATGPT_REVIEW_PROTOCOL.md)、[AGENTS.md](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/AGENTS.md)、[README.md](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/README.md) 与 [Phase R 导航](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/phase_r/README.md)
5. 简报 [60](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/phase_r/R22/60_channel_delay_methods_summary_20261204.md)、[Phase I 结果59](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/phase_r/R22/59_v4_phase_i_240_case_results_20261204.md)、[P0 pilot报告39](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/phase_r/R22/39_v4_p0_preliminary_research_assessment_20261123.md)、[物理机制与Baseline报告42](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/phase_r/R22/42_v4_physical_mechanism_and_baseline_gap_20261123.md)，以及 [V3.3方法信息条件说明](https://github.com/shy-sgsg/PGRCC/blob/d143371f90178e93f227281acba4f3b966de35ae/docs/research/phase_r/R22/V3_3_residual_task_gap_audit/02_method_information_conditions.md)
6. 只沿关键主张检查所需的估计器源码、统计结果与执行审计。完整 240-case 二进制 compact archives 和原始 IQ 未包含在 GitHub 快照或本 ZIP 中；不得声称已独立解压或重算这些文件。

## 请完成的工作

请把简报进一步整理成一份通俗、简洁、技术上准确的中文报告，供非信号处理专业读者理解。可提出更清楚的结构和措辞，但不得修改源码、研究总纲或实验记录，也不要引入没有证据支持的新结论。

重点检查并分别表述：

1. **方法分类是否准确：** D1 普通最小二乘、D2 幅度加权最小二乘、D3 Huber 鲁棒加权拟合、M1 物理模型拟合；区分这些估计器与 Fixed D3、Known correction、Current/C0 等实验对照条件。
2. **直接时延精度：** P0 单 seed pilot 的 10 个周期前缀估计中，M1 均值3.6629 ns、RMSE 0.3669 ns；Huber D3 均值3.5167 ns、RMSE 0.4937 ns；注入值4 ns。明确这只是单 seed 描述性证据，不把周期数当独立 seed。
3. **下游任务结果：** 240-case Phase I 的冻结主比较是 M1 causal-prefix 对 Fixed D3 的定位差和检测覆盖非劣；它不是跨 seed 的时延 RMSE 排名。准确复述报告中的差值、区间和统计门。
4. **H0 假警结果必须与时延估计排名分开：** Known correction 和 A0/0 ns 的 H0 两项事件均为30/30，说明系统级假警问题没有随Known时延校正消失；该事实不是 D1/D2/D3/M1 的时延估计精度指标，不可用来给估计器排名，也不能单凭它定位是CFAR、聚类、航迹管理还是其他环节的问题。可在报告中作为独立、简短的系统背景说明，不能混入时延估计方法优劣的判据。
5. **结论边界：** 说明目前 M1 在单 seed 直接时延误差上优于 Huber D3，并在确认矩阵的定位主终点上优于 Fixed D3；同时说明并无跨 seed 直接时延RMSE主终点，因此不能将前者扩写为普遍精度优势。总体GMTI系统门控与时延估计器质量是两个不同问题。

请指出简报中的任何数值、公式、算法角色或信息条件错误，并给出对应文件/代码依据。若证据不足，标为 `NOT_VERIFIED`，不要自行补全。最后给出一版建议的精简报告正文和不超过5条的修改说明。

## 证据包内容

本 ZIP 同时提供固定快照的研究治理文件、简报、历史 pilot 与 Phase I 报告、统计汇总及相关源码。它不包含 240 份完整二进制 archives、原始 IQ 或目标真值原文件；逐文件运行身份与限制见 Phase I 报告和审计 JSON。
