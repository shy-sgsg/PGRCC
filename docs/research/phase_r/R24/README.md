# R24：密云实测数据通道补偿

本阶段在未经修改的 7kg Native CUDA 处理代码上，对密云原始四通道回波进行幅度与通道时延补偿对照。评估关注 CSI 杂波抑制、静止散射点保持和候选检测；没有独立硬件时延真值时，不把场景有效时延估计解释为硬件标定精度。

## 阅读顺序

1. `01_7kg_processing_chain_audit.md`：处理位置、符号约定、运行路径和冻结配置。
2. `02_experiment_manifest.json`：数据块、12 个条件、输入及二进制身份。
3. `02_results_and_analysis.md`：Native CUDA 结果、比较口径和限制。
4. `03_chatgpt_review_prompt.md`：绑定固定 commit 的独立审查入口。
5. `R24_CHATGPT_REVIEW_PACKAGE_20261207.zip`：报告、机器 manifest、每条件关键运行证据、源码快照、分析表和图。

审查包 SHA-256：见 [`R24_CHATGPT_REVIEW_PACKAGE_20261207.zip.sha256`](R24_CHATGPT_REVIEW_PACKAGE_20261207.zip.sha256)。包内 `evidence_index.json` 提供每份证据文件的 SHA-256。

## 数据与运行状态

数据块来自 R23 全捕获扫描清单 `../R23/evidence/raw_screen/full_capture_scan/`。原始数据留在只读数据卷；运行时只临时提取单个 256-PRT 波束块。抽取结果核对协议头、连续计数器、导航时间和 R23 通道 RMS，之后按阶段清理临时 IQ。

R24 采用逐条件 manifest 支持断点续跑。只有明确完成且运行身份完整的条件才进入结果表；失败、中断和缺失条件保持显式状态。评价矩阵共 216/216 Native CUDA case，保留每条件 runtime XML、日志、阶段 timing、CSI/ROI、运行时配置和 compact metrics。只保留代表块的压缩 RD 数组；原始 IQ、完整全矩阵 RD maps 和 CUDA binary 不重复打包。

本次 `PERFORMANCE_VERIFIED` 仅指共同参考功率结果在指定 18 个实测配对块上的描述性验证；噪声底、CCR、Pd/Pfa、硬件时延真值准确度和带真值的目标保持均未验证。候选检测不得直接称为虚警。

## 临时数据清理记录（2026-12-07）

完成审查包 CRC、逐文件 SHA-256 和源码快照核验后，删除了以下可再生成或已由审查包覆盖的 `/tmp` 结果，共回收 `1,193,382,915` bytes：

| 已删除临时目录 | bytes | 原因 |
|---|---:|---|
| `/tmp/pgrcc_r24_validation` | 290,400,702 | 临时波束块副本与早期 smoke；原始密云分片仍可访问，提取偏移和哈希有记录 |
| `/tmp/pgrcc_r24_matrix_20261207_pilot01` | 254,036,102 | A2 开发 pilot 的关键运行证据已归档 |
| `/tmp/pgrcc_r24_matrix_20261207_representative01` | 253,968,544 | 早期代表块重跑，后续代表块结果已归档 |
| `/tmp/pgrcc_r24_matrix_20261207_representative02` | 253,969,195 | 代表块运行文本证据已归档 |
| `/tmp/pgrcc_r24_matrix_20261207_evaluation03_regional` | 57,061,366 | 216 个正式 case 的关键运行证据已归档 |
| `/tmp/pgrcc_r24_matrix_20261207_evaluation01` | 41,686,256 | 因 A2 窗口与评估区重叠而排除；保留排除 manifest |
| `/tmp/pgrcc_r24_matrix_20261207_evaluation02` | 41,676,040 | 逐案等价性材料已归档，evaluation03 的对应结果已归档 |
| `/tmp/pgrcc_r24_mplcache` | 286,460 | 可再生成的绘图缓存 |
| `/tmp/pgrcc_r24_matplotlib_cache_20261207` | 286,460 | 重复绘图缓存 |
| `/tmp/pgrcc_r24_a2_dev_v2` | 11,790 | 开发估计表已归档 |

另删除了工作树中 16 份已逐字节收录在审查 ZIP 内的源码快照副本（`1,100,388` bytes），保留 Git 中的 `source_manifest.json` 和 ZIP 内完整源码。原始只读密云 IQ、报告、分析表、配置、manifest 和审查 ZIP 均保留。

测试后清除了本阶段生成的 Python/pytest 缓存，共 `322,310` bytes；这些缓存均可自动重建。
