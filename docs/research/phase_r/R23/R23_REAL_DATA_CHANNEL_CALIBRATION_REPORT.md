# R23 密云实测通道误差与时延筛查简报

日期：2026-12-07

状态：`SCREENING_COMPLETE / PERFORMANCE_NOT_VERIFIED`

## 结论摘要

对密云 2026-11-20 四组真实回波的首分片进行 Native CUDA 单波位处理与原始通道筛查后，**目前没有任何方法被验证为可靠的真实硬件通道时延估计器**。

- 对原始 C1/C2 信号应用 D1、D2、D3 相位斜率拟合，各自中位数都约为 `0.39 ns`，但 56/56 个波位样本的拟合 `R² < 0.5`。D1/D2/D3 是对同一观测量的三种拟合方式，数值接近不等于它们找到了真实硬件时延。
- 16 倍过采样互相关的中位有效时延为 `0.521 ns`，它与相位斜率方法使用同一段回波，也没有独立校准真值，不能当作准确度基准。
- Production 的 `ctdr_static_residual` 输出了几何模型条件下的相对相位和幅度诊断；其状态是 `diagnostic_only_reference_required`，`applied=false`。它没有估计或修正通道时延。
- R23 因而只确认了“原始数据有可观测的通道间差异，现有简单标量时延估计缺少可信拟合”；**没有证明真实时延为 0.39 ns，也没有证明 D1、D2、D3 或 M1 哪个更好**。

## 身份与范围

| 项目 | 身份 |
|---|---|
| PGRCC 分支 | `codex/unknown-system-error-next-stage` |
| 分析启动时 PGRCC HEAD | `7823e2c49b4cb886d2e8066ac14abb5f1150bbec` |
| 实测处理仓库 | 本地 7kg 源码树；目录无可用 Git commit 身份 |
| 原始记录 | 4 组、125 个 `.dat` 分片，共 `66,412,609,536` bytes；另有 `export_Mission 1.out`（44,061,280 bytes），未用于本分析 |
| 本次原始数据读取量 | 每组第 1 个 512 MiB 分片，共 `2,147,483,648` bytes；未复制 IQ |
| 抽样单位 | `capture × wave position`，每组波位 2–15，共 56 个完整波位块；同一 capture 内样本相关，不作独立 seed 解释 |
| 生产处理 | RTX 3050 Laptop 上的 Native CUDA `GMTI_pipe_core` 单波位诊断；非完整扫描或正式性能基准 |

首分片扫描对读取到的全部 `16,352` 个完整 PRT 检查了 256-byte 帧头、帧尾标志、包长字段和连续计数；四组均未发现 PRT 计数间断。每个首分片尾部有 2,048 bytes 不足一个 PRT，按分片边界截断处理，未作为完整脉冲解码。分析器同时保存了所有 125 个 `.dat` 文件名和大小，但只对实际读取的 4 个首分片计算了 SHA-256。其余 121 个分片没有读取或哈希。

协议与当前回放配置给出的假设是：256-byte header、8192 个快时间采样、4 路交织 int16 I/Q、`131,328 bytes/PRT`、采样率 `120 MHz`。这是数据格式和回放配置交叉核验，不是独立硬件规格证明。当前配置中的 `fc=16.5 GHz`、`Br=80 MHz`、`PRF=2000 Hz`、`Tr=1 μs`、`sample_delay=3.8 μs` 也应视为回放假设；随附配置说明提醒历史记录可能不完全符合模板标称值。

## 方法说明

| 方法 | 做法 | 本次用途与限制 |
|---|---|---|
| D1：普通最小二乘 | 对 `FFT(C1) × conj(FFT(C2))` 的相位与正频率作直线拟合；每个频点等权 | 简单基线；真实回波含多散射体时，直线斜率不一定代表通道硬件时延 |
| D2：幅度加权最小二乘 | 与 D1 相同，按互谱幅度加权 | 降低弱频点影响，但无法消除多径、杂波和几何混合 |
| D3：Huber 加权拟合 | 在 D2 上对偏离直线较大的频点迭代降权 | 鲁棒拟合基线；不能修复“单一线性相位模型不成立” |
| 16×互相关峰 | 对两通道全快时间互相关作过采样，取 ±2 个采样范围内的峰 | 同源信号的交叉核对，不是独立真值 |
| Production `ctdr_static_residual` | 从处理后的 F1/F2 扣除几何相位，再作稳健圆相位估计，并给出相对幅度诊断 | 估计的是相对相位/幅度诊断，不是群时延估计；必须有参考相位才可应用于定位 |
| M1 Physics-Matched | 使用仿真 Stage2 的分数延迟传递模型拟合残余时延 | **本次不评估**：没有证明该仿真延迟算子代表这套实测硬件的复频率响应 |

D1/D2/D3 的时延符号约定为正值表示 C2 相对 C1 延迟。合成 0.20 样点延迟的自检中三种拟合都得到 `1.667 ns`、`R²=1`；互相关得到 `1.563 ns`。该检查只验证代码的符号和单位，不证明实测数据估计正确。

## 原始回波筛查结果

### C1/C2：主要比较通道

| 方法 | 时延中位数 (ns) | P10–P90 (ns) | `R²` 中位数 | `R² < 0.5` |
|---|---:|---:|---:|---:|
| D1 | 0.397 | −0.519 至 1.816 | 0.052 | 56/56 |
| D2 | 0.388 | −0.528 至 1.896 | 0.040 | 56/56 |
| D3 | 0.393 | −0.479 至 1.747 | 0.040 | 56/56 |
| 16×互相关峰 | 0.521 | 0.521 至 1.042（P10–P90） | 不适用 | 不适用 |

强功率窗口仅在 wave 8 的 C1 数据中选取，每组 3 个窗口，共 12 个。C1/C2 的窗口 D3 时延中位数为 `−0.411 ns`，P10–P90 为 `−1.537 至 1.744 ns`，其中 8/12 个窗口 `R² < 0.5`。窗口选取按 C1 功率完成，没有独立目标/校准器标签。

### C1/C4：补充通道观察

C1/C4 的 D3 时延中位数为 `0.141 ns`，P10–P90 为 `−1.568 至 2.257 ns`，56/56 的 `R² < 0.5`。它只能作为探索性观察：活动 Production 配置仅使用 C1/C2，且尚未确认原始四路数据与物理天线/接收通道的对应关系。

### 幅度及通道可用性

- 原始振幅比 `RMS(C2)/RMS(C1)` 中位数为 `1.341`，P10–P90 为 `1.281–1.370`。
- `RMS(C4)/RMS(C1)` 中位数为 `0.824`，P10–P90 为 `0.816–0.836`。
- 所抽取的 56 个波位中，C3 的 `234,881,024` 个 int16 I/Q 数值全为零。

这些幅度比反映了这批空间回波中的接收幅值差异；受天线方向图、场景散射和通道映射影响，不能直接视作硬件增益校准值。C3 全零也只适用于本次抽样，不能外推到未读取分片。

## Native CUDA 单波位诊断

运行使用本地 7kg 源码树中的 `configs/data_replay/gmti_type2_miyun_1125.xml` 临时派生配置，输入为 `245kmMMTI20261120222139_1.dat`，选择 wave position 1、256 PRT、单 beam。主处理配置为 4 路 int16 输入但仅读取通道 1/2，`active_gmti_channel_count=2`、`gmti_cancel_mode=legacy_2ch`、四通道融合关闭、CSI 通道对齐模式为 `none`。原配置的校准默认关闭；本次仅在临时 XML 打开诊断计算，并令 `reference_valid=false`。

| 输出 | 结果 | 可支持的解释 |
|---|---:|---|
| CTDR 相对相位诊断 | −2.781 rad（−159.34°） | 依赖当前回放几何和静态相位模型；不是已知参考下的绝对相位误差 |
| 相对幅度诊断 `|C1/C2|` | 0.701 | 只作模型条件下诊断；没有应用增益修正 |
| 相干度 / 残余相位 RMSE | 0.962 / 0.281 rad | 本 beam 的拟合质量摘要，不代表延迟估计精度 |
| 样本数 / 鲁棒内点数 | 3314 / 1054 | 处理阶段统计 |
| 校准状态 | `diagnostic_only_reference_required` | `valid=true`，但 `reference_valid=false`、`applied=false` |
| 互通道时延 / range shift | 未估计 | `estimated_range_shift_bins=null`；range-shift gate 未启用 |

CSI 的 `CA_ROI_dB` 为：active support `5.401 dB`，强功率前 1% 为 `7.563 dB`，前 0.1% 为 `10.650 dB`。这是单波位的杂波/噪声混合功率下降，不是校准收益或目标保持结果。该波位没有可用目标真值；输出 detection CSV 只有表头，没有可评价的目标检测记录。

## 证据边界和审计缺口

1. **不能作时延准确度或方法排名。** 没有独立硬件时延真值、注入参考或经测量认证的校准反射体；估计值是场景和通道几何加权后的有效观测。
2. **覆盖范围有限。** 只读了四组记录各自首个 512 MiB 分片，其他 121 个 `.dat` 分片未读取；每组仅一个局部时间片。56 个波位块不能视作 56 个独立实验重复。
3. **通道映射与几何未闭合。** XML 中 `d_chan=0.17 m`，同时列出的 `channel_position_1/2/3=0/0.08/0.16 m`；目前没有硬件接线图或测量记录证明这两组参数怎样映射到实际四路通道。
4. **运行元数据有已确认错误。** 原始 XML 和 PRT 长度支持 `int16`，但 runtime dump 的 `payload_format` 写成 `float32_ch1_iq_ch2_iq`。`runtime_diagnostics.cpp::payloadFormat()` 对 Type-2 固定输出此字符串。此处按 XML 和包长判读，未据错误字符串把输入解释成 float32。
5. **软件身份只有哈希。** 本地 7kg 源码树没有可用 Git commit；Production manifest 记录 `git_commit=unknown`。本报告记录二进制与关键源码文件 SHA-256，但不能证明这些当前源码哈希就是该二进制的确切编译输入。
6. **日志及计时边界。** manifest 标记 `algorithm_log=not_available`。`run_manifest` 的进程起止跨度约 5.05 s，而 `timing_metrics.csv` 的 end-to-end 记录约 45.30 s，且 `main_total` 起始时间被写成 1970 年；因此不把总运行时间作为性能指标。
研究文献中，宽带阵列通道均衡会处理随频率变化的幅相响应；移动平台被动雷达研究也使用杂波驱动的多阶段通道校准。但那些研究使用各自的模型和标定条件，不能替代本平台的独立硬件真值。可参考 [宽带数字阵列雷达通道均衡方法](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/joe.2019.0033)、[移动平台被动雷达三阶段互通道校准](https://www.mdpi.com/1424-8220/21/1/69) 和 [AgileDARN HF 雷达幅相校准](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2020RS007138)。

## 阶段状态与后续建议

| 项目 | 状态 |
|---|---|
| 只读解析器与汇总器实现 | `IMPLEMENTED` |
| 四组首分片与 Native CUDA 单波位运行 | `EXECUTED` |
| 抽样协议/通道差异描述 | `EVALUABLE`（描述性、有限） |
| 真实硬件时延精度或估计器性能 | `NOT_EVALUABLE` |
| 算法收益 | `PERFORMANCE_NOT_VERIFIED` |

**建议的下一步不是比较 D1/D2/D3 的排名，而是先建立独立参考：**确认实际通道接线与基线，使用内部耦合/已知宽带注入信号或测量过几何的校准目标取得参考复频响；用一部分数据估计每通道的频率响应和群时延，再在不同波位/时段的留出数据上验证。只有参考可重复、模型跨场景成立后，才比较标量时延、频率相关均衡和 Production 校准对 CSI 与任务指标的影响。当前不建议把这项真实数据筛查升级为 AI 研究或训练。

## 复现与证据

从 PGRCC 仓库根目录执行抽样原始数据分析（不会复制 IQ；会读取每组首分片并在临时目录输出小型 CSV）：

```bash
python3 scripts/phase_r/analyze_miyun_raw_channel_delay.py \
  --raw-root '/path/to/密云跑车1125' \
  --out-dir /tmp/pgrcc_r23_raw_screen \
  --selected-cycles 0 \
  --max-shards-per-capture 1
python3 scripts/phase_r/summarize_miyun_raw_channel_delay.py \
  --blocks-csv /tmp/pgrcc_r23_raw_screen/miyun_channel_delay_blocks.csv \
  --windows-csv /tmp/pgrcc_r23_raw_screen/miyun_channel_delay_top_windows.csv \
  --out /tmp/pgrcc_r23_raw_screen/miyun_channel_delay_summary.json
```

Native CUDA 单波位实际命令、运行 manifest、runtime 配置、校准诊断、CSI 摘要和阶段计时见 [`evidence/production_single_wave/`](evidence/production_single_wave/)。原始分片身份及 56 行波位结果见 [`evidence/raw_screen/`](evidence/raw_screen/)。审查范围和文件哈希见 [`R23_EXECUTION_MANIFEST.json`](R23_EXECUTION_MANIFEST.json)。原始 IQ 未放入仓库或审查包。
