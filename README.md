# 基于大模型的接触网领域智能问答系统研究

English title: **A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field**

## Flash 补充研究与结题审阅入口

**[打开结题手册](outputs/iteration-20261226/expansion/打开结题手册.html)**　[本人复核与提交顺序](outputs/iteration-20261226/expansion/收尾与本人复核.md) · [实验、复算和文件索引](outputs/iteration-20261226/expansion/README.md) · [400 次如何对应 296 份初评](outputs/iteration-20261226/expansion/lineage/README.md)

| 用途 | 12 月 26 日新增 Flash 实验版 |
|---|---|
| 交大中期 | [交大模板 PPT](outputs/iteration-20261226/expansion/defense/OCS_Midterm_Flash_EN.pptx) · [中英稿](outputs/iteration-20261226/expansion/defense/OCS_Midterm_Flash_CN_EN.pdf) · [黑白附件二](outputs/iteration-20261226/expansion/school/5.2023115799_黄俊凯_中期检查报告.pdf) · [待核项](outputs/iteration-20261226/expansion/school/填表与中文对照.md) |
| 利兹报告 | [英文技术报告](outputs/iteration-20261226/expansion/completion/OCS_Final_Report_Flash_EN.pdf) · [Word](outputs/iteration-20261226/expansion/completion/OCS_Final_Report_Flash_EN.docx) · [英文实验附录](outputs/iteration-20261226/expansion/report/Flash_Supplement_EN.pdf) · [录音与跟读](outputs/iteration-20261226/expansion/demo/录音与跟读.html) |
| Viva | [PPT](outputs/iteration-20261226/expansion/defense/OCS_Viva_Flash_EN.pptx) · [中英稿](outputs/iteration-20261226/expansion/defense/OCS_Viva_Flash_CN_EN.pdf) · [36 题练习](outputs/iteration-20261226/expansion/打开结题手册.html#drill) · [问答 PDF](outputs/iteration-20261226/expansion/defense/OCS_Viva_Flash_QA_CN_EN.pdf) |
| 问答与核验 | [问答 8501](http://127.0.0.1:8501) · [本人复核 8516](http://127.0.0.1:8516) · [252 项测试](outputs/iteration-20261226/expansion/reproduce/clean-install.json) · [逐项验收记录](outputs/iteration-20261226/expansion/验收记录.md) · [压缩包检查](outputs/iteration-20261226/expansion/reproduce/package.json) |

十一月五组首测 400 次和本轮 744 个补充位置分开分析。新对照统一请求 DeepSeek Flash，64 道可答题中直接问答初评 6 道完整，B3 为 52 道，兼具完整性与逐条引用支持的有 48 道。提问方式、提供的材料和校验同时改变。初评与制题有同一软件助手参与，本人原文复核、签署、会议认可与本人英文解说待完成。

本机审阅包位于 `outputs/iteration-20261226/expansion/OCS_Flash_结题审阅包.zip`。压缩包限内部审阅。Git 跟踪源文件、生成器和校验清单，省略重复的大包。完整检出后在仓库根目录运行 `python -B outputs/iteration-20261226/expansion/package.py` 可离线重建。建议用 Python 3.12 核验，解压后先读内部 README。档案主机使用项目的 `.venv-win` 环境。

## 补充实验前的中期与结题资料

下表保留早期版本与当时的数字。Flash 版中期主讲到第 8 页，另有 9 页隐藏备答。两版讲稿请与各自演示文稿配套使用。

**2026 年 12 月 26 日**　[打开项目手册](outputs/iteration-20261226/打开项目手册.html) · [中期至结题文件清单](outputs/iteration-20261226/README.md) · [大白话讲解](outputs/iteration-20261226/大白话讲清项目.md)

| 任务 | 直接入口 |
|---|---|
| 交大中期答辩 | [英文 PPT](docs/OCS_Midterm_Defense_EN.pptx) · [PDF](docs/OCS_Midterm_Defense_EN.pdf) · [双语稿](docs/OCS_Midterm_Defense_EN.md) · [离线练习室](outputs/midterm-2027-01-04/打开练习室.html) · [中期离线包](outputs/midterm-2027-01-04/OCS_中期答辩离线包.zip) |
| 交大中期报告 | [附件二 Word](outputs/midterm-2027-01-04/school/5.2023115799_黄俊凯_中期检查报告.docx) · [5 页黑白 PDF](outputs/midterm-2027-01-04/school/5.2023115799_黄俊凯_中期检查报告.pdf) · [待核字段](outputs/midterm-2027-01-04/school/填表与中文对照.md) |
| 本地系统与本人复核 | [系统说明](project/qa_system/README.md) · [本机查询](http://127.0.0.1:8501) · [原文复核](http://127.0.0.1:8516) · [复核启动](project/qa_system/start_review.cmd) · [五题入门](outputs/iteration-20261226/本人原文复核.md) |
| 利兹结题审阅 | [英文报告](outputs/iteration-20261226/report/OCS_Final_Report_EN.pdf) · [Viva](outputs/iteration-20261226/viva/OCS_Viva_EN.pptx) · [讲稿](outputs/iteration-20261226/viva/OCS_Viva_CN_EN_Script.pdf) · [双语问答](outputs/iteration-20261226/viva/OCS_Viva_QA_CN_EN.pdf) · [跟读录音](outputs/iteration-20261226/video/录音与跟读.html) |
| 恢复研究与准备提交 | [软件源码包](outputs/midterm-2027-01-04/OCS_QA_source.zip) · [复现指南](outputs/iteration-20261226/repro/REPRODUCE.md) · [补充方案](outputs/iteration-20261226/PROTOCOL.md) · [统计明细](outputs/iteration-20261226/tables/pooled-and-category.csv) · [两校材料清单](outputs/iteration-20261226/portfolio/README.md) |

交大场次暂按 2027 年 1 月 4 日准备。依群通知，英文讲 5 分钟完成内容，在第 8 页结束。5 页隐藏备答用于 3–5 分钟中文问答。核准并签署交大中期报告后带纸质两份。利兹技术报告、录屏和 Portfolio 均为审阅材料。本人核查、真实认可与签字、个人录音和校内链接待核实。

**研究范围**　系统供技术文档学习与查阅。25 份标准来自 15 个文件，共 3,341 个文本块及向量。演示库与冻结库隔离，默认本地检索。原 400 次 Flash 首次记录、9 次恢复及 296 条初评分开留存。初评和制题由同一助手参与，单人事后复核不能建立独立评分一致性。检索命中可针对原参考位置复算，参考位置同样需要校核。

**主要发现**　在 64 道已限定标准及年版的可答题上，BM25、Dense、Hybrid 前五命中分别为 62、49、61。补充的无编号口语问法只有 12 个事实，分别命中 2、8、9。版本检查提前挡下缺版，完整两版竞争的生成效果尚待验证。门控省下 4 次生成，两组无依据回答初评仍各为 1/80。另行的 140 条模型响应、16 次双版节选检索和 12 月 26 日补充诊断均不改写主实验。

**程序验收**　本机项目、解压副本和[全新隔离环境](outputs/iteration-20261226/checks/clean-install.json)各通过 249 项测试，另有 21 项离线浏览器检查。工程复现、实际问答表现和学生判分分开记录。[恢复回执](outputs/iteration-20261226/checks/restoration.json) · [软件验收](outputs/iteration-20261226/checks/software.json) · [浏览器验收](outputs/iteration-20261226/checks/browser.json) · [展示检查分母](outputs/iteration-20261226/tables/display-population.csv)

## 开题、过程与历史材料

本人确认英文 Proposal 于 2026-10-26 完成学生及导师审核签字。下列资料分别对应各阶段。

- [开题材料入口](开题材料/README.md)：英文学校表格式 Proposal（2026-10-16）、修改报告、Week X 甘特图与实验方案。
- [交大开题报告](开题材料/交大开题报告/README.md)：按老师意见补充研究论证、三张图示及正文两端对齐，冲突以附件九为准；可编辑Word及9页PDF（2026-11-04）。
- [Progress Journal 工作目录](docs/progress_journal/README.md)：Weeks 8–16 周志材料、第 17 周准备笔记、计划及分日证据。已确认的提交和本地草稿分开核对。
- [问答系统入口](project/qa_system/README.md)：本地界面、DeepSeek 配置、建库及实验命令。
- [11 月结题预览归档](outputs/closing/README.md)保留当时的 6 页报告、Viva、复现资料及合成旁白预览。当前审阅版见上表。
- [完整研究执行入口](outputs/research/WORKFLOW_CN.md)包含原文核查、开发校准、冻结、五组实验及评分汇总。[当前状态](outputs/research/STATUS_CN.md)与[实测结果](outputs/research/closing-experiment/measured_results.json)记录已完成工作。
- `@26-27新版资料/`：学校原始要求与模板。
- `毕设资料/`：提供的参考实现和技术资料，保留原貌。
- `project/task1/`：规范等领域资料；`project/task2/`：图纸资料。
- [前期审查](outputs/project-review/README.md)记录迭代前识别的问题。[12 月 13 日中期第二版](outputs/midterm-v2/README.md)保留[17 篇文献与研究定位](outputs/midterm-v2/research/相关工作与研究定位.md)和[模型核验与逐题归因](outputs/midterm-v2/research/模型核验与逐题归因.md)。
