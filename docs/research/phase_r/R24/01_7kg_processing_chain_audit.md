# R24：7kg 密云双通道处理链审计

日期：2026-12-07
范围：只审计本机 `/home/shy/AIR/7kg` 当前 Native CUDA Type2 双通道回波链和 R24 实际运行配置；本阶段未修改 7kg 算法、定位、检测或跟踪代码。

## 1. 执行身份

| 项目 | 实际身份 |
|---|---|
| GPU | NVIDIA GeForce RTX 3050 Laptop GPU，4 GiB |
| 实际执行文件 | `/home/shy/AIR/7kg/build-cuda/GMTI_core` |
| Binary SHA-256 | `80a2d8d5d97911ae3b8fac4ede6b2d7da126745d152d1d52f8c6b592086896c9` |
| 基础 XML | `configs/data_replay/gmti_type2_miyun_1125.xml` |
| 基础 XML SHA-256 | `cca64a0ef4b495b9334a31b026dd6bef25013ceaeccc3538594de79f3bf345ca` |
| 7kg Git commit | `unknown (source tree has no readable Git commit)` |
| PGRCC runner | [run_matrix.py](../../../../scripts/phase_r/r24/run_matrix.py)；执行时没有把其 SHA 写入 case manifest，本审查包记录当前脚本 SHA，不能据此声称有运行时 runner 哈希证明 |

10 个 runner 声明的 7kg 源文件哈希与 evaluation03 矩阵 manifest 中的执行身份相符，并在制作快照前逐一复核。另快照了 `channel_calibration.hpp`、`rg_correct.cpp`、CUDA 相位应用、GO-CFAR 系数头文件及基础 XML。逐文件身份见 [`source_manifest.json`](evidence/7kg_source/source_manifest.json)；完整源文件副本位于审查 ZIP 的 `evidence/7kg_source/`。快照包含源码，不包含二进制；记录的 Binary SHA 可确认执行文件身份，但因 7kg 树没有可读 Git commit，不能由 Git 历史证明该 binary 精确由当前源码构建而来。

每个完成条件另保存实际 runtime XML、Native CUDA stdout/stderr、`run_manifest.json`、`timing_metrics.csv`、运行时配置 dump、CSI tap 和 ROI 几何、compact metrics 及检测候选表。可移植路径索引见 [实验 manifest](02_experiment_manifest.json) 中 `case_metrics.csv` 路径字段，以及审查包里的 `evidence/evaluation03/`。

## 2. 基础运行配置

本次基础 XML 和运行时 dump 记录的主要参数为：

| 参数 | 运行值 | 含义 |
|---|---:|---|
| `pulse_len` | 8192 | 脉冲压缩输入长度 |
| `range_fft_len` | 8192 | 距离压缩 FFT 长度 |
| `range_compress_len` | 1024 | 输出距离采样数 |
| `pulse_num` | 256 | 每个实验块的 PRT 数 |
| `fc` | 16.5 GHz | 载频 |
| `Br` | 80 MHz | 带宽 |
| `fs` | 120 MHz | 快时间采样率 |
| `Tr` | 1 μs | 脉冲宽度 |
| `PRF` | 2000 Hz | 脉冲重复频率 |
| `sample_delay_us` | 3.8 μs | 距离起点/采样延时，不是通道间时延 |
| 处理距离索引 | 0–1023 | 本次运行的有效距离范围 |
| `pf` | `1e-6` | CFAR 配置的名义目标虚警概率参数 |
| CFAR | GO，guard 4，background 16 | 运行时配置 dump 的实际值；dynamic CFAR 关闭 |
| 通道校准 | `channel_calibration_enable=false` | 静态 CTDR 残余校准未应用 |

`pf=1e-6` 是门限算法参数，不是本次实测 Pfa。没有独立 H0/noise-only 区域和标签，本次不从候选计数推导实测虚警率。

## 3. 时延补偿：实际作用点、方向和单位

XML 接口字段为 `channel1_minus_channel0_group_delay_ns`，单位是 ns。结构体注释规定正值表示 CH1 相对 CH0 滞后。生产路径在频域脉压前调用：

```text
compress_one(data1, 0.0)
compress_one(data2, configured_delay_ns)
```

CUDA 先对第二路数据执行 8192 点 FFT，再按有符号 FFT bin 计算

\[
f_k = k_{signed}f_s/N_{FFT},\qquad
X_2[k] \leftarrow X_2[k]\exp(j2\pi f_k\tau),
\]

随后乘匹配滤波器频响并逆变换。它是**快时间分数群时延校正**，在距离压缩之前作用于第二通道；不是慢时间 P38 相位斜率，也不是 `sample_delay_us`。实现源码位于审查 ZIP 的 `evidence/7kg_source/src/gpu/rangeCompress_device.cu` 与 `evidence/7kg_source/src/processOnePeriod.cpp`。

R24 三种时延条件实际是：

| 条件 | 运行值 | 参数来源 |
|---|---:|---|
| D0 | 0 ns | 不增加快时间群时延校正 |
| D1 | +0.2904516845087627 ns | 开发采集的 R23 `12_d3` Huber 场景有效估计中位数；固定用于独立评价块 |
| D2 | 每评价块单独取值 | 对应块的 R23 `12_d3` Huber 场景有效估计 |

R23 的 238 个波位汇总中，`12_d3` Huber 中位数约 0.396 ns，但其相位斜率拟合普遍较弱，且没有独立硬件时延真值；该值不能被解释为硬件校准真值。R24 的 D1 取值是**开发集参数**，并非把 R23 全采集的 0.396 ns 直接代入。

此前提到的“0.66 ns”也不适用于本批密云数据。可检索到的 7kg 配置是 `configs/xiaochang.xml` 中 **−0.662 ns**；注释说明其符号和作用对象为另一套 Xiaochang 配置。密云基础 XML 未使用此值，R24 的 D1/D2 也没有使用它。跨采集条件直接移植该数值没有依据。

R24 的 [delay_compensation_math.py](../../../../scripts/phase_r/r24/delay_compensation_math.py) 和配套测试只验证分数时延相位 ramp 的数学符号、频率 bin 与单位换算；它不是独立硬件真值，也不替代实测任务效果。真实 CUDA 运行由上表的 runtime XML 与二进制身份证明。

## 4. 幅度补偿和双通道 CSI

`calib_coef` 通过 CUDA 对第二通道的距离压缩数据逐复样本乘系数，随后进入 Doppler/CSI 链。A0–A2 使用普通复数相减模式；A3 显式使用现行 `legacy_min_magnitude`，复现逐单元最小幅度均衡后相减。

| 条件 | 实际含义 | 运行规则 |
|---|---|---|
| A0 | 不另作线性幅度补偿 | `calib_coef=1` |
| A1 | 固定离线系数 | `calib_coef=0.7665225996689708`，乘在第二通道；系数为开发数据上 C2/C1 幅度比中位数的倒数，在三组评价采集中保持不变 |
| A2 | 每块自动幅度估计 | 选定参考回波上的包络最小二乘系数；每个评价块运行时 XML 保存实际值 |
| A3 | 当前生产逐单元最小幅度相消 | `calib_coef=1`，CSI 模式 `legacy_min_magnitude`；每个单元两路均衡到两者较小幅度后做复数相减 |

A2 的参考窗来自原始快时间 `[2048,3072)` 内选取的 128 个高 C1 功率样本，评价距离样本使用 `[0,1024)`，两者不重叠。A2 估计定义为

\[
\hat a=\frac{\sum_i |C_{1,i}| |C_{2,i}|}{\sum_i |C_{2,i}|^2},
\]

并乘在 C2 上。开发集上 RMS 比、稳健中位比和包络最小二乘比的 CV 分别约 2.11%、2.44%、2.10%，故冻结采用包络最小二乘。A2 在评价块的系数均值 0.7555、标准差 0.01535、范围 0.7353–0.7876。

R24 没有改变 P38 慢时间相位拟合和距离维 `rg_correct_CUDA` 路径。CSI 的干涉相位估计、P38 对齐、距离相位校正和减法仍由 7kg 原处理链执行，只有 A/D 参数按条件改变。

## 5. P38、距离相位和静态 CTDR 定位补偿

- `rg_correct_CUDA` 估计距离索引相关的初相校正，CUDA 将该相位乘到数据上。生产处理先进行 DBS 路径并保存 `phase_map_rg_correction`，之后 CSI 路径仍执行其自身的距离相位校正。R24 没有更改这些估计和应用步骤。
- P38 从慢时间 Doppler/相位观测拟合斜率与截距，用于慢时间几何相位对齐和定位参考。它与快时间 `channel1_minus_channel0_group_delay_ns` 属于不同量和不同算子。
- `estimateStaticCtdrResidual` 使用选中散射点及通道数据生成 CTDR 残余幅相诊断。7kg 的运行时配置中 `channel_calibration_enable=false`、`channel_calibration_reference_valid=false`；虽然 `channel_calibration_apply_to_localization=true`，前置使能和有效参考门不满足，因此偏置不应用。
- 当静态校准明确启用且参考有效时，代码只从定位使用的距离相位校正中扣除获准的常量残余；它不会重新写 P38 截距，也不进入 CSI 通道输入。R24 中该路径关闭，因而没有对 P38 截距和静态 CTDR 常量作重复校正。

定位使用当前检测点的相位观测 `phase_map`，与 P38 拟合得到的 Doppler 参考相位比较，并使用同一目标距离 bin 的 `phase_map_rg_correction`；受门控的 CTDR 校正只作用于定位的距离相位项。R24 的目标是杂波输出对照，未以目标定位结果评判某一种 A/D 方法。

## 6. CFAR 与本阶段能评价的量

本次使用运行时实际记录的 GO-CFAR、名义 `pf=1e-6`、guard 4、background 16。CSI 杂波带和带外输出走 7kg 生产路径；候选检测数从实际 Detection CSV 汇总。CFAR 参数或 Detection/定位/跟踪代码没有在各条件间改动。

CSI 区域的 common-reference CA 定义为

\[
CA=10\log_{10}\frac{\overline P_{C1,\mathrm{common}}}
{\overline P_{out,\mathrm{region}}},
\]

每块的 C1 参考、ROI、杂波带和 top-power mask 在其 12 个配对条件间相同。它量化输出相对共同 C1 输入参考的功率比，不等同于扣除热噪声后的 CCR。由于没有独立噪声功率，CCR/噪声受限判别均为 `NOT_EVALUABLE`。

CFAR 候选不是已确认虚警。本批没有可独立核验的目标/静止散射真值，故候选计数可描述其输出数量与空间位置，不能用来算 Pd、Pfa 或断言某个散射体被误检。

## 7. 配置与数据身份的复核入口

- [R24 实验 manifest](02_experiment_manifest.json)：18 个评价块、12 条件、参数范围、输入身份、CUDA 执行状态。
- [7kg 源码快照与哈希](evidence/7kg_source/source_manifest.json)。
- [R23 通道时延实测报告](../R23/R23_REAL_DATA_CHANNEL_CALIBRATION_REPORT.md)及其输入 manifest：描述性估计与硬件真值边界。
- 实际每条件 XML、stdout/stderr、配置 dump、阶段 timing、CSI tap/ROI、候选表包含在 [ChatGPT 审查包](R24_CHATGPT_REVIEW_PACKAGE_20261207.zip)；审查包中的 `evidence_index.json` 给出归档成员路径和 SHA-256。
