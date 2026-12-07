# R23 审查包导航

本阶段使用密云真实回波检查通道幅相差异、有效时延观测和当前 Production 校准实现。原始 IQ 始终留在本机只读数据卷，没有复制到仓库或审查包。

## 阅读顺序

1. [研究总纲](../../RESEARCH_MASTER_PLAN.md)、[动态研究状态](../../RESEARCH_STATUS.md)和[研究决策日志](../../RESEARCH_DECISION_LOG.md)。
2. [R23 实测简报](R23_REAL_DATA_CHANNEL_CALIBRATION_REPORT.md)，先看结果和限制。
3. [R23 全研究报告](R23_FULL_STUDY_REPORT.md)及[Word 版](R23_FULL_STUDY_REPORT.docx)，查看数据、Production 路径和分析细节。
4. [ChatGPT 独立审查请求](CHATGPT_REVIEW_REQUEST.md)，按固定科研快照审查。
5. [执行身份 manifest](R23_EXECUTION_MANIFEST.json)，核对运行、输入和源码身份。
6. [`evidence/raw_screen/full_capture_scan/`](evidence/raw_screen/full_capture_scan/)：125个分片的完整性与哈希清单、238行选定波位统计、汇总 JSON。
7. [`evidence/figures/`](evidence/figures/)和[`evidence/production_single_wave/`](evidence/production_single_wave/)：全量扫描图及单波位 CUDA 诊断证据。
8. `scripts/phase_r/analyze_miyun_raw_channel_delay.py`与`scripts/phase_r/summarize_miyun_raw_channel_delay.py`：原始流解析与描述性汇总脚本。
9. [临时文件清理台账](R23_TEMP_CLEANUP_LEDGER.json)。

[下载 ChatGPT 审查包 ZIP](R23_CHATGPT_REVIEW_PACKAGE.zip)

## 当前结论

全部125个原始分片已读取、协议校验并逐文件 SHA-256 记录；估计器只对预定周期中的238个完整波位块计算。C1/C2 D1、D2、D3有效时延中位数为0.387、0.398、0.396 ns，D3有228/238个样本的相位斜率拟合`R²<0.5`。因此这扩展了场景描述，没有建立硬件时延真值或估计器准确度排名。Production 的`ctdr_static_residual`是无参考相位/幅度诊断，`applied=false`，不估计时延。

阶段状态：`EXECUTED / DESCRIPTIVE_EVIDENCE_EXPANDED / PERFORMANCE_NOT_VERIFIED`。
