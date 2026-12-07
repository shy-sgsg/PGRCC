# R24：密云实测数据通道补偿

本阶段在未经修改的 7kg Native CUDA 处理代码上，对密云原始四通道回波进行幅度与通道时延补偿对照。评估关注 CSI 杂波抑制、静止散射点保持和候选检测；没有独立硬件时延真值时，不把场景有效时延估计解释为硬件标定精度。

## 阅读顺序

1. `01_7kg_processing_chain_audit.md`：处理位置、符号约定、运行路径和冻结配置。
2. `02_experiment_manifest.json`：数据块、12 个条件、输入及二进制身份。
3. `02_results_and_analysis.md`：Native CUDA 结果、比较口径和限制。
4. `03_chatgpt_review_prompt.md`：绑定固定 commit 的独立审查入口。
5. `R24_CHATGPT_REVIEW_PACKAGE_20261207.zip`：报告、机器 manifest、每条件关键运行证据、源码快照、分析表和图。

## 数据与运行状态

数据块来自 R23 全捕获扫描清单 `../R23/evidence/raw_screen/full_capture_scan/`。原始数据留在只读数据卷；运行时只临时提取单个 256-PRT 波束块。抽取结果核对协议头、连续计数器、导航时间和 R23 通道 RMS，之后按阶段清理临时 IQ。

R24 采用逐条件 manifest 支持断点续跑。只有明确完成且运行身份完整的条件才进入结果表；失败、中断和缺失条件保持显式状态。评价矩阵共 216/216 Native CUDA case，保留每条件 runtime XML、日志、阶段 timing、CSI/ROI、运行时配置和 compact metrics。只保留代表块的压缩 RD 数组；原始 IQ、完整全矩阵 RD maps 和 CUDA binary 不重复打包。

本次 `PERFORMANCE_VERIFIED` 仅指共同参考功率结果在指定 18 个实测配对块上的描述性验证；噪声底、CCR、Pd/Pfa、硬件时延真值准确度和带真值的目标保持均未验证。候选检测不得直接称为虚警。
