# 通道时延估计方法与结果简报

日期：2026-12-04

用途：供 ChatGPT 独立检查并进一步润色/扩展；数值和科研结论以列出的固定报告及机器证据为准。

## 一句话结论

当前实现中有三种“拟合相位斜率”的估计器（D1、D2、D3）和一种显式使用通道几何及 Stage2 分数延迟模型的估计器（M1）。单 seed pilot 的直接时延误差指标中 M1 优于 Huber D3；240-case 确认矩阵则显示 M1 相对 Fixed D3 的下游定位主终点更好。两者是不同层次的证据，不能把定位差异当成时延 RMSE，也不能外推单 seed 的估计精度。

## 这些名字分别是什么

| 方法/条件 | 通俗解释 | 在实验中的角色 |
|---|---|---|
| D1 普通最小二乘 | 每个有效频点一票，拟合相位随频率的直线斜率 | 斜率基线；不是 V4 确认矩阵的主要校正方法 |
| D2 幅度加权最小二乘 | 信号强的频点权重大，信号弱的权重小 | 加权斜率基线；不是 V4 确认矩阵的主要校正方法 |
| D3 / Huber D3 | 先按频点强度加权，再降低偏离直线很远的频点权重 | V4 中与 M1 并列的盲校正方法；逐周期使用当前及过去数据 |
| M1 Physics-Matched | 用已报告的通道几何和 Stage2 分数延迟模型，寻找最能解释观测信号的残余时延 | V4 的盲校正方法和冻结主比较方法；逐周期使用当前及过去数据 |
| Fixed D3 | 使用历史校准得到的固定校正值，不按当前 case 重新估计 | 强传统固定基线，不是在线估计器 |
| Known correction | 使用实验注入的真实时延值修正 | 仅作已知误差校正上限参考；真值不提供给盲估计器 |
| Current / C0 | 不做时延校正 | 未知误差对照条件 |

D1、D2、D3 的共同思路是：比较 C1、C2 的互谱相位与频率的关系。可粗略理解为“相位线倾斜得越多，两通道相差的时间越长”。D1、D2、D3 的差别主要在于频点权重和异常点处理。M1 则不是单纯拟合一条线，而是显式把报告的电子扫描几何时延、载频相位和 Stage2 的线性分数延迟模型放入预测，再拟合额外残余时延。

V4 的 Huber D3（实现名 `D3_Huber_weighted_LS`）先用观测互谱除以几何参考互谱，展开剩余相位，再按互谱幅度加权并作 Huber 鲁棒拟合。M1 对相同 ON 原始 C1/C2 和报告几何进行物理模型拟合；两者均不读取注入时延真值、配对 OFF 或未来周期。每个周期只使用该周期及之前的输入。代码入口见 [V4 因果前缀执行器](../../../../scripts/phase_r/run_r22_cuda_pilot.py) 和 [时延物理模型](../../../../scripts/phase_r/physics_matched_delay.py)。

## 结果：哪个更好，要看评价层次

### 单 seed pilot 的时延数值

一个 P0 工程 pilot 中，注入值为 4 ns，统计的是10个周期前缀估计：

| 估计器 | 估计均值 | 相对4 ns偏差 | RMSE |
|---|---:|---:|---:|
| M1 causal-prefix | 3.6629 ns | −0.3371 ns | 0.3669 ns |
| Huber D3 causal-prefix | 3.5167 ns | −0.4833 ns | 0.4937 ns |

因此，在这个单 seed 场景里，M1 估计值更接近4 ns。10个周期前缀不是10个独立 seed；这些数字不能证明 M1 在其他场景也更准。[P0 pilot 报告](39_v4_p0_preliminary_research_assessment_20261123.md)

### 240-case 确认矩阵的任务结果

冻结主比较是 M1 causal-prefix 对 Fixed D3，评价的是下游任务结果，不是时延估计误差排名：

- 三个速度层共同成功机会上的位置误差差 **M1 − Fixed D3 = −18.738 m**，95% seed-cluster bootstrap-t 区间 **[−20.344, −17.245] m**；按预先批准的门槛通过。
- 检测覆盖差 **−0.322 个百分点**，95% paired-t 区间 **[−0.520, −0.124] 个百分点**；满足 −1.0 个百分点非劣界值。
- 这不能说明 M1 的时延估计比 Fixed D3 更准确；它说明 M1 在本次确认条件下带来了更好的下游定位结果，并保持了预设的检测覆盖非劣性。

### 独立的系统级背景：H0 假警门

H0 假 Detection 和假确认航迹门属于检测/聚类/跟踪链的系统级评价，不是时延估计精度指标，也不用于 D1/D2/D3/M1 排名。结果中 PK Known correction 与 A0/0 ns 的两项 H0 事件都是30/30；这说明假警问题并未随已知时延校正消失，但仅凭该结果不能定位到具体处理环节。**本报告不把 H0 失败作为反对任何时延估计器的证据。**

所以可以说：**M1 在本次确认矩阵的定位主终点优于 Fixed D3，且检测覆盖满足预设非劣门；直接的时延误差优势目前仅有单 seed pilot 支持。** Phase I 的冻结主终点是定位和检测覆盖，并未把跨 seed 的时延 RMSE 设为主要终点。[Phase I 结果报告](59_v4_phase_i_240_case_results_20261204.md)

## 需要避免的误读

1. Known correction 直接使用真值，只是可恢复上限参考，不能与盲估计器并列称为可部署算法。
2. Fixed D3 是固定校准值，不能把它当作每个 case 都重新估出的 D3。
3. P0 的单 seed 时延误差更小，不等于 240-case 已证明 M1 的时延 RMSE 优于 Huber D3。
4. H0 假警结果是独立系统级指标，不得用来判定时延估计器优劣；它应单独报告，也不能由此推断具体是哪一处理环节出错。
5. 所有结果均来自仓库记录的仿真与 Native CUDA Production 条件，不证明真实机载平台的时延分布。

## 给审查者的重点

请核对 D1/D2/D3/M1 的信息条件和模型差异是否解释准确；检查 P0 pilot 的单 seed 数值与 Phase I 确认性结果是否被分开；说明“定位更好”与“H0 假警门失败”并存时，报告应如何避免把局部指标写成总体性能胜出。不要把软件实现存在或一次估计接近真值扩写成普遍有效性结论。

## 主要证据

- [R22-V4 Phase I 结果报告](59_v4_phase_i_240_case_results_20261204.md)
- [R22-V4 P0 pilot 结果](39_v4_p0_preliminary_research_assessment_20261123.md)
- [物理机制与传统基线比较](42_v4_physical_mechanism_and_baseline_gap_20261123.md)
- [旧版 batch 与 V4 causal-prefix 信息条件说明](V3_3_residual_task_gap_audit/02_method_information_conditions.md)
- [D1/D2/D3 原始频谱估计器](../../../../scripts/estimate_channel_delay.py)
- [M1 与 Huber D3 物理匹配实现](../../../../scripts/phase_r/physics_matched_delay.py)
- [M1 输入与几何读取](../../../../scripts/phase_r/run_r12_physics_matched_delay.py)
- [机器统计结果](evidence/v4_phase_i/analysis_final/r22_v4_confirmatory_analysis.json)
- [逐 seed 主终点 CSV](evidence/v4_phase_i/analysis_final/r22_v4_seed_level_primary.csv)
- [H0 seed 结果 CSV](evidence/v4_phase_i/analysis_final/r22_v4_h0_seed_results.csv)

完整 Native CUDA compact archives 与原始 IQ 未包含在本报告中；请按 Phase I 审查材料的限制说明，不得声称从 GitHub 包独立解压复核了这些二进制成员。
