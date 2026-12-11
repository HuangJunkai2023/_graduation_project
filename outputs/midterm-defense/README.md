# 接触网标准问答系统 · 交大中期答辩

黄俊凯（Junkai Huang），交大学号 2023115799，指导教师黄德青教授。项目英文题目为 **A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field**。本包整理截至 2026 年 12 月 11 日可以复核的成果。

## 放映与练习

| 想做的事 | 文件与操作 |
|---|---|
| 正式放映 | [可编辑 PowerPoint](OCS_Midterm_Defense_EN.pptx) · [同版 PDF](OCS_Midterm_Defense_EN.pdf) · [20 页总览](previews/overview.png)。第 1–16 页主讲，17–20 页备问。 |
| 控制时长 | 在 PowerPoint「幻灯片放映 → 自定义幻灯片放映」选择 Full briefing 或 Five-minute route。精简路线跳过第 7 页；两条路线均保留目录及四张 PART。 |
| 按页练习 | [正式中英文逐字稿](training/OCS_Midterm_CN_EN_Script.md) · [五分钟中英文逐字稿](training/OCS_Midterm_5min_CN_EN.md)。每页备注与讲稿对应，短路线也写进相应备注。现场任选一种语言。 |
| 先弄懂项目 | [30 秒与两分钟讲法、认知图和自测](training/项目通俗讲解.md) · [两页图解随身卡](training/中期答辩随身卡.pdf)。 |
| 回答老师提问 | [18 组中英文问答及二次追问](training/OCS_Midterm_QA_CN_EN.md) · [现场演示与五分钟提问演练](training/现场演示与五分钟提问.md)。 |
| 准备中期材料 | [检查表学生稿](school/4.2023115799_黄俊凯_中期检查表_学生部分.docx) · [三页检查报告](school/5.2023115799_黄俊凯_中期检查报告_学生审阅稿.docx) · [当届院表转填和签署](school/填报与签署说明.md)。同目录有对应 PDF。 |

本机按逐页实际生成的语音波形和指图留白计时。正式版英文 7:42、中文 7:38；五分钟版英文 4:49、中文 4:51。尚无学生现场实讲录音。当届安排公布了电子专业中期工作的周次，详细时长按往届同专业 8 分钟汇报、5 分钟提问准备。[计时明细](validation/rehearsal.json) · [2027 届工作安排](https://leeds.swjtu.edu.cn/info/1034/24454.htm) · [2026 届同专业安排](https://leeds.swjtu.edu.cn/info/1034/19564.htm)

## 一道题怎样贯穿汇报

第 4–5 页用真实的扭矩测试仪问题说明，同一句回答即便带引用，也可能答错对象。第 7–8 页沿着标准号、年份、检索片段、门控和引用回到 TB/T 2074-2020 的 PDF 文件第 10 页。第 10–12 页把“找段落、找版本、何时停止”变成五组受控比较。第 14 页从另一个真实错误讲到软件修复。第 15 页把尚需独立复核和扩展的部分交代清楚。

| 研究问题 | 正式首次结果 | 中期的新核查 |
|---|---|---|
| RQ1　前五段能否找到原文 | BM25 62/64，Dense 49/64，Hybrid 61/64。完整正确回答各为 59、45、57。 | 四份额外 PDF/DOCX 各预定三题，BM25 定位命中 9/12。逐项保留三个漏检。 |
| RQ2　能否遵守指定年份 | B3 与 A1 均为 0/68 错版。冻结库同一系列只有一个可用年份。 | 核对两组 2010/2020 版原件。八道独立书目检索题的首位目标命中为开启 8/8、关闭 2/8。 |
| RQ3　证据门控能否改善回答 | B3 与 A2 均为 1/80 个无支持回答、14/16 合理拒答、0/64 误拒答。 | 370 段候选留下 348 段，影响五题，四题清空全部候选。 |

11 月实验使用 20 道开发题、80 道测试题和 400 个首次槽位，九次恢复另记。12 月从归档原始结果与评分复算，完整汇总与原记录相同。正式可答题的证据来自五份 PDF。研究采用同一助手工作流制题和盲配评分，执行者与方式已记录，独立专家评分仍待进行。本项目用于技术文档学习和查询。[开题方案](../../开题材料/Proposal_English_Final.pdf) · [正式结果、分母及成对区间](../closing/Results_Supplement_EN.md) · [补充实验与限制](research/研究核验与补充实验.md) · [评分方法调整](../research/PROTOCOL_ADJUSTMENT.md)

### 对照开题时定下的五个数值目标

| 开题计划第 3 页的指标 | 目标 | 完整 Hybrid 配置 B3 的首次结果 |
|---|---:|---:|
| 前五证据召回 Recall@5 | ≥80% | 61/64，95.3% |
| 整题完全正确 | ≥80% | 57/64，89.1% |
| 展示陈述的引用支持 | ≥90% | 140/141，99.3% |
| 不可答题合理拒答 | ≥80% | 14/16，87.5% |
| 可答题误拒答 | ≤10% | 0/64，0% |

B3 在这批题上达到以上五个预设目标。每一行有自己的分母。RQ2 与 RQ3 还要比较开关两组的差值；达到了一个单组目标，仍可能观察到两组持平。[开题计划第 3 页](../../开题材料/Proposal_English_Final.pdf) · [正式五组结果](../closing/Results_Supplement_EN.md)

## 软件改动与验证

冻结案例 test-079 在上文有两个标准时自行选了一本。新版保存读者的待答问题，提示选择标准或年份，支持明确编号和选项回复，并继续处理原问题。明确要求对比两个标准时继续双标准检索。114 项回归测试全部通过。本机真实浏览器验证了正常回答和打开原页、比较后澄清与恢复、缺版本和无证据；服务超时用本地注入验证。本次线上演示检查产生一次 DeepSeek 请求，返回用量 2,145 tokens。正式研究复算及补充检索均在本地完成。[软件核验记录](validation/software.json) · [应用流水线](../../project/qa_system/ocs_qa/pipeline.py)

标准启动入口运行在 [localhost:8501](http://127.0.0.1:8501)。实机核对了界面上 25 份文档、3,341 个块和 3,341 个向量，并用纯 BM25 找到第 10 页、打开原页。原件、研究库及密钥保存在本机。重启服务可用[Windows 启动入口](../../project/qa_system/start_windows.cmd)。[默认入口回执](validation/demo_entry.json)

## 模板、来源与复现

正文图表、文字、流程和数字由 PowerPoint 原生对象构成。照片和实拍界面用图像。原模板的母版、14 张版式和主题 XML 与成品逐字节一致。所有 20 页、4 页校方学生材料和 2 页随身卡均已渲染检查。另核对每页原生文字与 PDF 文字、备注与独立讲稿、可见文字边界及真实标题栏。通用检查器对模板字体 Calibri Light 和微软雅黑提示跨平台可用性，本机 PowerPoint 已打开和渲染，PDF 可用于其他机器放映。[交大原模板](../../docs/交大ppt模板-1.pptx) · [交付验证](validation/delivery.json) · [页面预览](previews/overview.png)

Windows 上使用已装的项目虚拟环境、PowerPoint、LibreOffice 及 ppt-master。源文件包括[原生模板排版](source/build_deck.py)、[逐页中英文内容](source/talk.json)、[Word 生成器](source/build_school.py)、[备注与自定义放映](source/finalize_presentation.py)、[验证脚本](source/validate_delivery.py)。从仓库根目录一键重建演示、稿件、PDF 和预览。演示截图从已保留的裁图读取，可在同一台电脑重建。

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File outputs/midterm-defense/source/rebuild.ps1
```

需要单独复算研究时，运行下列命令。它按指纹校验受控原件和归档，输出到本机研究工作目录。重新提问会产生一次新的观测，已保存的首次运行身份和错误清单用于正式结果。

```powershell
& ./project/qa_system/.venv-win/Scripts/python.exe -X utf8 outputs/midterm-defense/source/verify_research.py
```

第 20 页引用的方法来源包括 Lewis 等关于检索增强生成的研究（NeurIPS，2020）、Robertson 与 Zaragoza 关于 BM25 的综述（Foundations and Trends in Information Retrieval，2009）以及 Karpukhin 等关于稠密段落检索的研究（EMNLP，2020）。[Retrieval-Augmented Generation](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) · [The Probabilistic Relevance Framework](https://doi.org/10.1561/1500000019) · [Dense Passage Retrieval](https://aclanthology.org/2020.emnlp-main.550/)

接触网照片由 AlexHe34 拍摄，按 CC BY-SA 3.0 原比例使用，许可适用于该照片。界面图截取自本机项目的真实操作。[图片原件与署名](https://commons.wikimedia.org/wiki/File:Overhead-lines-railway.JPG) · [图片许可](https://creativecommons.org/licenses/by-sa/3.0/) · [随项目保存的署名](../proposal-defense/v2/source/assets/PHOTO_LICENSE.txt)
