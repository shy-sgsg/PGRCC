# R23 密云实测研究与 ChatGPT 审查包

## 固定审查快照

- 科研结果快照：[`ae5cdcb235d6b4689ae681e93eed5ecdcfa1a435`](https://github.com/shy-sgsg/PGRCC/tree/ae5cdcb235d6b4689ae681e93eed5ecdcfa1a435)
- 研究总纲 blob：`e637e3769bde7814298ff012d0f42301884e2985`，正文未修改。
- 给 ChatGPT 的独立审查提示词：[CHATGPT_REVIEW_REQUEST.md](CHATGPT_REVIEW_REQUEST.md)
- 下载审查包：[R23_CHATGPT_REVIEW_PACKAGE.zip](R23_CHATGPT_REVIEW_PACKAGE.zip)

把提示词链接和 ZIP 下载链接交给 ChatGPT 即可。提示词要求它先读取上述固定 commit 的研究总纲，再按双层审查流程检查完整报告、源码、配置和证据。

## 阅读顺序

1. [完整研究报告（Markdown）](R23_FULL_STUDY_REPORT.md)或[Word 版](R23_FULL_STUDY_REPORT.docx)。
2. [简要结果报告](R23_REAL_DATA_CHANNEL_CALIBRATION_REPORT.md)。
3. [执行身份与机器结果清单](R23_EXECUTION_MANIFEST.json)。
4. [`evidence/raw_screen/full_capture_scan/`](evidence/raw_screen/full_capture_scan/)：全 125 分片的完整性/哈希清单、238 个选定波位块、51 个强功率窗口和汇总 JSON。
5. [`evidence/production_single_wave/`](evidence/production_single_wave/)：Native CUDA 单波位配置、runtime 身份与诊断输出。
6. [`evidence/figures/`](evidence/figures/)和[`evidence/cpu_channel_calibration_math_test.cpp`](evidence/cpu_channel_calibration_math_test.cpp)：图表和 CPU 合成数学夹具。
7. 分析脚本：[`analyze_miyun_raw_channel_delay.py`](../../../../scripts/phase_r/analyze_miyun_raw_channel_delay.py)、[`summarize_miyun_raw_channel_delay.py`](../../../../scripts/phase_r/summarize_miyun_raw_channel_delay.py)、[`plot_r23_real_data_summary.py`](../../../../scripts/phase_r/plot_r23_real_data_summary.py)、[`audit_miyun_navigation_alignment.py`](../../../../scripts/phase_r/audit_miyun_navigation_alignment.py)。
8. [临时文件清理台账](R23_TEMP_CLEANUP_LEDGER.json)。

## 当前结论

已读取并校验四组真实回波的全部 125 个 `.dat` 分片，共 66,412,609,536 bytes、505,698 个完整 PRT；时延估计仅覆盖预选的 238 个完整波位块。D1、D2、D3 的 C1/C2 有效时延中位数分别为 0.387、0.398、0.396 ns，但其中 228/238 个 D3 相位斜率拟合 `R²<0.5`。这些是场景描述，没有建立真实硬件时延真值或估计器准确度排名。Production 的 `ctdr_static_residual` 是没有有效参考的相位/幅度诊断，`applied=false`，不估计群时延。

阶段状态：`EXECUTED / DESCRIPTIVE_EVIDENCE_EXPANDED / PERFORMANCE_NOT_VERIFIED`。原始 IQ 留在本机只读数据卷，没有放入 GitHub 或审查 ZIP。
