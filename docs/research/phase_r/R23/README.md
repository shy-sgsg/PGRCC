# R23 审查包导航

本包记录密云真实回波的通道间幅相与时延筛查。所有原始 IQ 留在本机只读卷，没有复制或上传。

## 建议阅读顺序

1. [研究总纲](../../RESEARCH_MASTER_PLAN.md)：了解长期 GMTI 研究目标。
2. [动态研究状态](../../RESEARCH_STATUS.md) 与 [研究决策日志](../../RESEARCH_DECISION_LOG.md)：确认 R23 前后的研究状态。
3. [R23 实测简报](R23_REAL_DATA_CHANNEL_CALIBRATION_REPORT.md)：查看科学问题、方法、结果和结论边界。
4. [ChatGPT 独立审查请求](CHATGPT_REVIEW_REQUEST.md)：按固定快照开展双层审查。
5. [执行身份 manifest](R23_EXECUTION_MANIFEST.json)：核对数据、运行、源码和设备身份。
6. [`evidence/raw_screen/`](evidence/raw_screen/) 与 [`evidence/production_single_wave/`](evidence/production_single_wave/)：检查机器结果和运行配置。
7. `scripts/phase_r/analyze_miyun_raw_channel_delay.py`、`scripts/phase_r/summarize_miyun_raw_channel_delay.py`：复现抽样与统计汇总。
8. [临时文件清理台账](R23_TEMP_CLEANUP_LEDGER.json)：查看本阶段删除的临时文件及保留证据。

[下载 ChatGPT 审查包 ZIP](R23_CHATGPT_REVIEW_PACKAGE.zip)

## 核心结论

当前 D1/D2/D3 对真实 C1/C2 回波都只有很低的相位斜率拟合度，不能据此宣称约 `0.39 ns` 是真实硬件时延，也不能比较方法优劣。Production 的相对相位/幅度输出是无参考的诊断值，不是时延估计，且没有应用校正。R23 的结论为 `PERFORMANCE_NOT_VERIFIED`。

## 抽样和数据边界

首分片样本覆盖四个 capture 的波位 2–15，共 56 个完整波位块。四组原始 `.dat` 共 125 个分片，约 66.4 GB；本次只读取、哈希每组首个 512 MiB 分片，总计 2 GiB。其余 121 个分片只保留文件名和大小清单，未读取或哈希。原始 IQ 不在 GitHub、审查 ZIP 或本目录中。
