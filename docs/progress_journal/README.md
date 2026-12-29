# ELEC3801 Progress Journal

项目：A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field。学生：Junkai Huang（黄俊凯，201804121）；导师：Deqing Huang（黄德青）。

本目录从 **2026-10-27，Week 8** 开始维护。Journal 是随研究推进形成的 CPD 记录；已有代码为验证对象，不能据代码存在与否推定研究目标已完成，也不能把过去的实现改写为未来某周首次实现。

## Week 17 核对与后续准备

截至 2026 年 12 月 15 日，**Week 14 已由本人确认提交**。[Week 8–14 逐条核对与英文澄清](已提交周志核对单.md)依据本次粘贴的文本。原稿保持不变，确认情况单独登记在[证据索引](EVIDENCE_INDEX.md)。[离线周志工作本](preparation/Journal_Workbook.html)可按周保存、预览和导出正文，保留旧版浏览器中的个人草稿。请另存备份。

| 周次 | 写作重点 | 需要在该周核对的事实 |
| --- | --- | --- |
| [15](WEEK_15.md) | Evidence Gate 与引用检查 | 用同一条引文检验换对象、漏条件和边界变化，核对 050 与两组实际保留数。[本周证据](evidence/week15/README.md) |
| [16](WEEK_16.md) | M3 系统集成 | 12 月 23 日[本机浏览器检查](evidence/week16/browser_2026-12-23.json)，14 步，学生核对中。 |
| [17](WEEK_17.md) | M4 冻结核验与交大中期准备 | 12 月 28–29 日[中期图例、开发集选参与版本对照](evidence/week17/README.md)。英文稿待本人核对。 |
| [18](preparation/Week_18.md) | Symposium 与五组实验 | 英文预备稿含两道重试案例。待当周补入实际核查和活动记录，交大中期与 Leeds Symposium 分开写。 |
| [19](preparation/Week_19.md) | 检索与版本 | 解释 008 替代证据，区分版本检索与完整回答。 |
| [20](preparation/Week_20.md) | M5 答案及消融分析 | 分清 64 道可答题、141 条引用陈述和 80 道测试题的分母。 |
| [21](preparation/Week_21.md) | M6 报告与演示 | 核实本次报告、16 项 LO、本人视频及 Portfolio 的实际状态。 |
| [22](preparation/Week_22.md) · [23](preparation/Week_23.md) | 计划休息 | 核实课程安排。确实没有活动时简述原因和影响。 |
| [24](preparation/Week_24.md) | M7 最终检查 | 核对复现、文件、视频权限、真实认可记录及提交回执。 |

Week 15 的计划日期为 12 月 14–20 日。新版只把 15 日的核验列为本周工作，12 月 8 日和 13 日的检查保留为准备资料，原实验仍属于 11 月。试验执行者和阅读范围见证据记录。请核对本人实际参与的部分和个人判断，按课程规定处理辅助说明。若旧稿已经发布，见核对单末尾的更正示例。Week 16 和 17 的原提纲保留备查。Week 18–24 的材料单独放在 `preparation/`。文献均为建议研读，按实际阅读记录影响。未来的出席、反馈、审批和提交都未预填。跨学期周次以课程通知为准。

## 依据与优先级

1. 本人确认已于 **2026-10-26** 完成学生、导师签署的 Project Proposal，尤其是 Gantt、Table 1、O1–O5 和 RQ1–RQ3。
2. [How to Keep Your Progress Journal](../../@26-27新版资料/5.Progress%20Journal%20Guides_ELEC3801_How_to_Keep_Your_Progress_Journal.docx)：第1–3节规定记录频率与真实性，第4节规定内容，第6节说明 Portfolio 对应关系。
3. [ELEC3801 Handbook](../../@26-27新版资料/1.Handbook_ELEC3801_Handbook_2026-27.docx)：Section 3、Table V 及 Appendix 2 的 Professional Conduct 评分要求。
4. 本周实际代码、测试输出、实验记录、研究笔记、Git 与本人提供的事实。

仓库可读的 [Proposal PDF](../../开题材料/Proposal_English_Final.pdf) 与[内容源](../../开题材料/01_Proposal_Draft_EN.md)用于核对方案；本次未找到单独的已签字扫描件，本地 PDF 的签名栏仍为空。**审核签字日期依据本人本次确认，不声称已检查到签字图像或收到提交回执。** 如签字稿内容与本地稿不同，以签字稿为准，在计划中记录差异，不擅自修改已签署方案。证据来源见 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md)。

Proposal 截止为课堂确认的 **Week 8，2026-10-29，14:00 UK**，优先于手册旧 Week 7。Week 8 覆盖10月26日至11月1日，其草稿仅记录截至10月27日的事实；新增Week 9草稿覆盖11月2–8日、实际记录截至11月4日，不预写本周剩余日期。后续采用课程周号，跨学期日期不从连续周算术推导为正式校历。春节项目休息按 Proposal 保留2027年2月1日至14日（规划 Week 22–23）。

## 学校要求与本项目写法

| 项目 | 执行方式 |
| --- | --- |
| 每周记录 | Week 5–24，考试周除外；清楚命名 `Progress – Week X`。本目录不补造 Weeks 5–7 的历史日志；已有真实记录可按原日期索引。 |
| substantial progress | 说明技术活动、观察、处理办法、选择理由、反思及下一步。300–500英文词是本项目建议长度，不是课程硬性字数。没有活动时如实记录并处理进度问题。 |
| 七段结构 | Objectives；Technical Progress；Problems and Approaches；Engineering Decisions；Reflection；Plan for Next Week；Evidence。第一篇简述项目目标，后续聚焦当周。 |
| 写作语言 | 第一人称英文、英国工程项目风格。Proposal 正文采用第三人称的约定不套用到反思日志。学生须核对、理解并改成自己的表述，按课程要求如实说明 AI 辅助。 |
| 证据呈现 | 在 Minerva 正文直接放文字、表格、清晰小图和图注；不只贴路径或附 Word/PDF。每项关键结论有方法、观察和来源，注意资料许可及文件大小限制。 |
| 会后摘要 | 每次真实导师会议后记录讨论、反馈和带负责人/期限的行动；不因 Proposal 签字而自动认定一次正式会议。 |
| Review Documents | 10份、每份最多2页：会议记录、一张总结 slide、两次会议间的 Journal 反思摘要。第 n 次会议后准备第 n 份，至少提前1天通过 Teams 分享给第 n+1 次会议。第10份仍须于 Week 24 截止前分享并获得认可。 |
| Portfolio | 按时间顺序收齐10份 Review Documents，放在最终报告之后；实际分享、认可日期与方式另记。Professional Conduct/Portfolio 占20%，其中进展和监督参与、Portfolio 各占该部分50%。 |
| 休息周 | 计划休息不自动豁免 Journal、会议或 Review 义务。Weeks 22–23 如实记录实际活动或无活动及计划影响，不虚构技术进展。 |
| 最终交付 | Week 18 compulsory Symposium；Week 24报告、Portfolio及≤5分钟视频；Weeks 25–27 Viva。最终报告用学校 IEEE 双栏模板、技术正文至最后参考文献最多7页，含反思及16项 LO 证据表。 |

## 文件入口

- [WEEKLY_PLAN.md](WEEKLY_PLAN.md)：Weeks 8–24 的验证、实验、写作安排，含并行任务与里程碑。
- [WEEKLY_TEMPLATE.md](WEEKLY_TEMPLATE.md)：每周草稿与当周事实采集结构。
- [WEEK_08.md](WEEK_08.md)：当前 `Draft`，Minerva 可复制正文位于 `# Progress – Week 8` 至文末；含标题、小标题和证据表共424英文词，不计本地维护元数据。
- [WEEK_09.md](WEEK_09.md)：截至2026-11-04的 `Draft`，去除Markdown格式后约382词；环境隔离、接口合成验证、初步语料检查及真实Embedding配置缺口。
- [Week 9证据包](evidence/week09/README.md)：依赖快照、12项现有测试、7个合成响应检查、候选清单与只读数据库统计，含复查命令。
- [Week 10草稿](WEEK_10.md)和[证据包](evidence/week10/README.md)记录11月10日的文档处理、元数据与索引复核。
- [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md)：证据、发生时间、支持范围及后续实际工作登记方式。
- [SUPERVISION_LOG.md](SUPERVISION_LOG.md)：真实审核/会议记录、后续行动及 Review Document 索引。
- [WEEK_11.md](WEEK_11.md)及[Week 11证据](evidence/week11/README.md)记录11月17日的语料、索引与BM25只读复核，正文约416词，状态Draft。
- [WEEK_12.md](WEEK_12.md)及[Week 12证据](evidence/week12/README.md)为11月17日提前准备的Dense检索草稿，正文约421词；计划周为11月23–29日，实际检查日期保留为11月17日，待当周核对后发布。
- [WEEK_13.md](WEEK_13.md)及[Week 13证据](evidence/week13/README.md)为11月17日提前准备的Hybrid检索草稿，正文约434词；计划周为11月30日至12月6日，明确保留11月12日既有校准与11月17日复核的日期。
- [WEEK_14.md](WEEK_14.md)记录12月8日的版本过滤复核，覆盖现有版、缺版、冲突年份和改年份追问。[原核验记录](evidence/week14/README.md)随已提交稿保留。
- [WEEK_15.md](WEEK_15.md)于12月15日更新，含六项合成检查、正式测试的门控对照、两篇论文的具体位置和 Week 16 追问计划。

11月17日新增的三篇均为英文七段式Draft，并包含可直接阅读的证据表。三篇按不同技术主题组织同一次只读复核，Week 12、13为提前准备稿。实际执行者与日期保存在证据记录，发表状态待本人确认。原周计划及既有Journal保持原有内容。

## 每周维护流程

**周初**：读取 Proposal 当周任务及 [周计划](WEEKLY_PLAN.md)，核对上周未完成事项和现有验证；选定本周实际要回答的问题、方法、完成标准和证据。计划采用将来时，不生成未来周的完成日志。

**进行中**：当日把活动日期、本人/工具分别完成的内容、命令与配置、输入范围、实际输出、失败原因、技术决定及证据路径追加到证据索引。确实计时才登记实际工时；计划工时不复制成实耗。API 调用在当周验证任务开展时执行，模型与费用以届时账户/接口事实为准。保护密钥及受限文档。

**周末**：只汇总本次时间窗口内且未在上一条 Journal 计入的工作；将旧验证标为背景。对照 Gantt、RQ 和实际结果撰写七段正文，核对每个过去时、数字和会议陈述。没有运行记录就不写“测试通过”；没有正式评估就不写指标提升。参数仅开发集选择，固定测试集不能用来改参数。

新条目默认为 `Draft`。本人确认正文可用时记为 `Approved for posting`。本人实际在 Minerva 发布并确认后，再按实际情况登记 `Published` 和日期。Git 仅保存文件版本。

周内可以更新尚未发布的当前草稿，明确 `recorded_through`；已发布条目的补充以新的实际日期记录，不改写原来事实，不倒签。没有过去日志时从现在如实开始，不生成貌似当时提交过的历史条目。

## 以后每周可重复使用的指令

> 生成 Week X Journal：按已签字 Proposal 和 docs/progress_journal 的周计划，核对本周实际工作与证据，更新证据及真实导师记录，写300–500词第一人称英文草稿和下周计划；不把旧实现算成本周成果，不虚构缺失结果，保留 Draft，等我确认发布。

周初也可使用：“开始 Week X：读取对应 Proposal 任务，给出本周验证清单、完成标准和需要保留的证据；先不写完成日志。”

## Week 9 历史检查

2026-11-04建立本地独立环境 `project/qa_system/.venv` 并使用 `-I` 排除继承的Python/ROS路径；依赖检查通过。没有改变共享环境或应用算法。真实Embedding密钥、地址及模型仍未配置，T05继续到Week 10；不能用12个mock/合成功能测试或7个合成向量响应案例代替在线接口验证。详见Week 9正文及证据包。
