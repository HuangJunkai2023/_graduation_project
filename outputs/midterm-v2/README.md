# 黄俊凯 · 交大中期答辩

**A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field**
西南交通大学－利兹学院　黄俊凯 Junkai Huang　学号 2023115799　指导教师黄德青教授
材料核对到 2026 年 12 月 13 日。系统面向技术文档学习与查询。铁路认证、工程审批及运营决策不在使用范围内。

## 答辩当天

[整套离线答辩包](OCS_Midterm_Defense_Kit.zip) 请先解压，再打开“请先阅读”。[准备度复核](准备度复核.md)列出当前证据与仍需本人核实的事项，供排练时自查。

| 使用场景 | 入口 |
|---|---|
| 正式放映 | [可编辑英文 PPT](OCS_Midterm_Defense_EN_v2.pptx) · [同版 PDF](OCS_Midterm_Defense_EN_v2.pdf) · [22 页总览](previews/overview.png) |
| 先弄懂再练习 | [通俗讲解和闭卷自测](training/项目通俗讲解.md) · [离线练习室](training/中期答辩练习室.html) · [练习室预览](previews/练习室.png) |
| 主讲 8 分钟 | [正式中英逐字稿](training/OCS_Midterm_CN_EN_Script.md)。第 1–17 页主讲，18–22 页备问。PowerPoint 自定义放映选 Full briefing。 |
| 主讲 5 分钟 | [精简中英逐字稿](training/OCS_Midterm_5min_CN_EN.md) · [精简路线 PDF](training/OCS_Midterm_5min.pdf)。PowerPoint 选 Five-minute route，保留目录和四张 PART，跳过第 6、8 页。 |
| 评委提问 | [30 组双语问答及二次追问](training/OCS_Midterm_QA_CN_EN.md) · [两页随身卡](training/中期答辩随身卡.pdf) |
| 现场演示 | [46 秒无声双语录屏](training/OCS_Demo.mp4) · [本机系统](http://127.0.0.1:8501) · [启动入口](../../project/qa_system/start_windows.cmd) · [45 秒操作和断网预案](training/现场演示.md) |
| 院表转填 | [检查表](school/4.2023115799_黄俊凯_中期检查表_学生部分.docx) · [中期检查报告](school/5.2023115799_黄俊凯_中期检查报告_学生审阅稿.docx) · [材料依据与签署说明](school/填报与签署说明.md) |
| 文献和逐题分析 | [17 篇文献与定位](research/相关工作与研究定位.md) · [原文核查与 20 题抽查方法](research/逐题分析与复核方案.md) |
| 研读和引用 | [9 页文献研读与实验答辩手册](training/文献研读与实验答辩手册.pdf) · [17 条 BibTeX](research/OCS_References.bib) |
| 联系导师前 | [两页导师沟通与中期核对单](training/导师沟通与中期核对单.pdf) · [可编辑提纲](training/中期核对与导师沟通.md) |
| 复查研究和程序 | [模型核验与逐题归因](research/模型核验与逐题归因.md) · [独立源码包](OCS_QA_v2_source.zip) · [软件文档](../../project/qa_system/README.md) |

本机语音合成加指图停顿得到正式版中文 7 分 37 秒、英文 7 分 38 秒，精简版中文 4 分 44 秒、英文 4 分 40 秒。各路线选择一种语言。实讲会随个人语速变化。[计时文件](validation/rehearsal.json)

[2027 届学院安排](https://leeds.swjtu.edu.cn/info/1034/24454.htm)列出电子专业中期检查在第七学期第 15–18 周。约 8 分钟汇报和 5 分钟提问沿用[上一届电子专业安排](https://leeds.swjtu.edu.cn/info/1034/19564.htm)作为排练假设。未核实本届具体场次和正式空表。两份校方材料是供学生及导师核对、转填的草稿，未代填导师意见、题目性质或签名。

## 这场汇报的主线

1. **第 4–6 页讲问题和研究依据。** 同一标准同一页有装配力矩允许偏差和仪器精度两类数值。引文确实存在，仍可能答偏。
2. **第 8–9 页讲实现。** 从选版本、检索和门控到模型生成与引文核对。真实记录展示了正常回答，也展示了 PDF 的正负号被读作汉字时为何暂停展示。
3. **第 11–13 页讲证据。** 开题的三项研究问题用同一批问题和五组配置分别检验。保留未获支持的假设。
4. **第 15–16 页讲改进。** 两种模型吃到完全相同的证据，比较可核对的引文。遇到原实验的错误，再说明交互和代码做了什么修改。第 17 页收束。
5. **第 18–22 页供追问。** 依次对应开题目标、权重和消融细节、模型漏项、评分依据和逐题对照。

| 问题 | 11 月原实验的可说结论 | 仍需核验 |
|---|---|---|
| RQ1 | 64 题前五命中，BM25 62、Dense 49、Hybrid 61。完整答对 59、45、57。 | 64 题证据集中于五份 PDF。在另四份来源中，BM25 命中 9/12 个指定位置。 |
| RQ2 | B3 和 A1 的错版数均为 0/68。冻结库每个系列只收录一个年份。 | [两系列两版的条款核查](research/双版本条款验证.md)单列。带编号时，首位选对年份及条款从 13/16 到 16/16。完整回答仍需验证。 |
| RQ3 | 打开门控，候选段落由 370 减至 348。无支持回答都为 1/80，合理拒答均为 14/16，误拒答均为 0/64。 | 两组最终指标持平。启发式规则会误收和误拦。 |
| 补充问题 | 同样的 70 份输入下，64 道可答题的展示引文目标重合为 Flash 50、Pro 56。另有 6 题无目标答案。 | 这是对已见问题的生成复查。不得把 56/64 称为答案正确率。 |

正式实验在 2026 年 11 月 12 日冻结并执行，含 400 个首次槽位和九次单独恢复。12 月 12 日用归档代码复算结果一致。每项性能结论依赖现有核查安排，同一助手工作流参与制题和配置遮蔽后的评分，独立领域评阅尚缺。[开题方案](../../开题材料/Proposal_English_Final.pdf) · [评分方式调整](../research/PROTOCOL_ADJUSTMENT.md) · [五组结果与分母](../closing/Results_Supplement_EN.md) · [复算及补充检索](research/observations.json)

## 如何复现

Windows 本机使用项目的 .venv-win、原版 PowerPoint、LibreOffice、ppt-master、Playwright 和系统本地语音。保留原始交大模板与学校身份，写入可编辑文字和图形。原图、程序界面和第 9 页实际符号的局部放大是位图。所有页面都含中英备注。可在仓库根目录运行以下命令。

```powershell
# 复核逐题关联，并生成仅限本机使用的原页核查工作台
.\project\qa_system\.venv-win\Scripts\python.exe -X utf8 outputs/midterm-v2/source/midterm_checks.py --desk
# 本机对照事先保存的方案、原件和节选，复算两种索引下的首位条文检索
.\project\qa_system\.venv-win\Scripts\python.exe -X utf8 outputs/midterm-v2/source/clause_probe.py
# 复核受控记录并生成汇总，无外部请求
.\project\qa_system\.venv-win\Scripts\python.exe -X utf8 outputs/midterm-v2/source/analyze_replay.py
# 用保存的截图、模板和逐页源文件重建答辩资料
powershell.exe -NoProfile -ExecutionPolicy Bypass -File outputs/midterm-v2/source/rebuild.ps1
# 从允许清单构建源码压缩包，解压后切到新副本执行全部软件测试
.\project\qa_system\.venv-win\Scripts\python.exe -X utf8 outputs/midterm-v2/source/check_portable.py
```

[排版源码](source/build_deck.py) · [逐页源稿](source/talk.json) · [交大模板](../../docs/交大ppt模板-1.pptx) · [版面和备注校验](validation/delivery.json) · [本机实测](validation/software.json) · [解压测试](validation/portable.json) · [练习室测试](validation/practice.json)

原文工作台和旧版节选需要本机授权文件。答辩包只收录课堂短片，重建时校验并复用该片。[录制过程](source/demo.cjs) · [字幕和导出](source/export_demo.py) · [视频校验](validation/demo_video.json)

源码包在既有 Windows Python 依赖下从独立目录通过 129 项测试。包内无个人密钥、研究库、受限标准和原始 API 输出。换电脑后可导入获准文档使用 BM25。本机“离线回放”需要受控记录。携带练习室 HTML 可以在另一台电脑上离线练习全部幻灯片和问答。原模板的 Calibri Light 和微软雅黑在其他系统可能替换，投影设备缺字时使用 PDF。

## 学术和图像来源

RAG 依据 [Lewis 等，2020](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html)。关键词检索参考 [Robertson 与 Zaragoza，2009](https://doi.org/10.1561/1500000019)。稠密检索参考 [Karpukhin 等，2020](https://aclanthology.org/2020.emnlp-main.550/)。其他研究出处见[可读开题材料](../../开题材料/01_Proposal_Draft_EN.md)。接触网照片由 AlexHe34 拍摄，按 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) 原比例使用。[照片来源](https://commons.wikimedia.org/wiki/File:Overhead-lines-railway.JPG) · [原署名](../proposal-defense/v2/source/assets/PHOTO_LICENSE.txt)。第 8 页符号放大取自项目本机 TB/T 2074-2020 文件第 10 页 5.6.2 条，按项目用途展示。原始标准留在本机。
