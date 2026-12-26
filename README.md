# 基于大模型的接触网领域智能问答系统研究

English title: **A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field**

**2026 年 12 月 26 日 · [交大中期答辩](outputs/midterm-2027-01-04/README.md)**

使用[主讲 8 页的英文 PPT](docs/OCS_Midterm_Defense_EN.pptx)、[配套 PDF](docs/OCS_Midterm_Defense_EN.pdf)及[双语稿](docs/OCS_Midterm_Defense_EN.md)。[离线练习室](outputs/midterm-2027-01-04/打开练习室.html)第 8 页结束，备用页 9–13 可跳转。现场携带[交大报告](outputs/midterm-2027-01-04/school/5.2023115799_黄俊凯_中期检查报告.pdf)两份。旧版入口仅供历史复查。

[查阅系统](project/qa_system/README.md)使用独立演示库。[本人复核](project/qa_system/start_review.cmd)单独保存原文判断及评分。原实验的 400 条首次记录、296 条初评和 9 次恢复记录分开保留。初评尚待本人核对。请先按[本人原文复核说明](outputs/iteration-20261226/本人原文复核.md)做 5 题试评。

12 月 13 日的[中期第二版](outputs/midterm-v2/README.md)保留[17 篇文献与研究定位](outputs/midterm-v2/research/相关工作与研究定位.md)和[模型核验与逐题归因](outputs/midterm-v2/research/模型核验与逐题归因.md)。

本机[系统](http://127.0.0.1:8501)默认本地检索，启用生成时可选择 DeepSeek V4 Pro 或 Flash。原 400 次首次观测保留当时的 Flash 设置。在已指定标准及年份的 64 道可答题上，混合检索的前五召回为 61/64，完整正确为 57/64。12 月的 140 次匹配输入实验只衡量引文重合等指标，独立专家评阅仍待进行。此前的[12 月 11 日版](outputs/midterm-defense/README.md)和利兹结题材料按各自时间保留。

本人确认英文 Proposal 于 2026-10-26 完成学生及导师审核签字。下列资料分别对应各阶段。

- [开题材料入口](开题材料/README.md)：英文学校表格式 Proposal（2026-10-16）、修改报告、Week X 甘特图与实验方案。
- [交大开题报告](开题材料/交大开题报告/README.md)：按老师意见补充研究论证、三张图示及正文两端对齐，冲突以附件九为准；可编辑Word及9页PDF（2026-11-04）。
- [Progress Journal 工作目录](docs/progress_journal/README.md)：Weeks 8–13 英文草稿、Weeks 8–24 研究计划、模板、证据及真实导师记录。
- [问答系统入口](project/qa_system/README.md)：本地界面、DeepSeek 配置、建库及实验命令。
- [结题交付包](outputs/closing/README.md)包含6页英文报告、交大模板Viva、中英讲稿、实测图表、复现资料及4分钟合成旁白审阅预览。本人音频与真实Portfolio认可资料仍待补齐。
- [完整研究执行入口](outputs/research/WORKFLOW_CN.md)包含原文核查、开发校准、冻结、五组实验及评分汇总。[当前状态](outputs/research/STATUS_CN.md)与[实测结果](outputs/research/closing-experiment/measured_results.json)记录已完成工作。
- `@26-27新版资料/`：学校原始要求与模板。
- `毕设资料/`：提供的参考实现和技术资料，保留原貌。
- `project/task1/`：规范等领域资料；`project/task2/`：图纸资料。

修订工程包解压后，Windows 默认编码与 UTF-8 模式各通过 109 项测试。另对 24 题、48 条存档输出进行遮蔽复核，复核与原评分一致。受控研究包完成来源恢复、冻结校验和全部指标复算，复算结果与原汇总一致。实测Hybrid优于Dense的检索召回，BM25的召回更高。版本过滤与Evidence Gate在本轮比较中的增量收益未获观测支持。复现范围与回执见[复现验证](outputs/closing/repro/VALIDATION_RESULT_CN.md)，方法调整见[核查协议](outputs/research/PROTOCOL_ADJUSTMENT.md)。
