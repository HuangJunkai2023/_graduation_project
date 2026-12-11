# 中期答辩中英文逐页讲稿 · 正式版

任选一种语言。按本机语音和下列指图留白，中文 7:38，英文 7:42。时长来自合成语音排练，个人语速会有差异。

打开同一份 PowerPoint，在「幻灯片放映 → 自定义幻灯片放映」选择 Full briefing。第 16 页结束主讲，随后按问题打开备份页。

时间为从开始算起的累计钟点，页码均对应主文件。

## 第 01 页　Midterm defence

中文 0:00–0:16　|　English 0:00–0:18

**中文**

各位老师好，我是西南交通大学利兹学院的黄俊凯，指导教师是黄德青教授。我研究的是如何在接触网标准里找到能核对的答案。今天我从一道实际答错过的题讲起。

**English**

Good morning. I am Junkai Huang, supervised by Professor Deqing Huang. My project helps readers check answers against overhead contact system standards. I will start with a question that one of our systems actually answered incorrectly.

## 第 02 页　Contents

中文 0:16–0:27　|　English 0:18–0:28

**中文**

我会顺着这道题讲四件事。它难在哪里，系统怎么查，实验看到了什么，以及我据此做了哪些改进。

**English**

I will follow the question through four steps: the reading problem, the working system, the experimental evidence and the changes made for this review.

## 第 03 页　Part 01 • The reading problem

中文 0:27–0:31　|　English 0:28–0:32

**中文**

先看读者真正需要从标准里查到什么。

**English**

First, what does a reader need from a standard?

## 第 04 页　What exactly is the reader asking for?

中文 0:31–1:08　|　English 0:32–1:06

指图动作　指向接触网照片，再看右侧问题。 中文留 4 秒，英文留 0 秒。

**中文**

照片里，列车上方的接触网给列车供电。我的研究对象是描述这些部件和试验的技术标准。想象一位同学第一次读试验方法。他搜“扭矩”，会看到仪器、紧固力矩和公差。几段话用词都很像，但回答前还要分清楚，问题在问哪个对象、指定哪一版，以及读者要回哪一页确认。系统服务的就是这样的学习和查阅场景。

**English**

The photograph shows the overhead line that supplies electricity to the train. My research concerns the documents about its components and tests. Imagine a student searching a test standard for the word torque. The search can bring up a measuring instrument, an assembly procedure and several tolerances. Before giving a number, the reader must identify the object being measured, the edition being consulted and the page that supports the answer. This is a document-learning task.

## 第 05 页　A citation can support the wrong answer

中文 1:08–1:50　|　English 1:06–1:53

指图动作　先指左侧 N·m，再指右侧百分号。 中文留 5 秒，英文留 2 秒。

**中文**

这就是正式测试里的第 41 题。问的是 2020 版 TB/T 2074 对扭矩测试仪精度的要求。Dense 找到了装配时允许的力矩误差，引用也能在原文找到，可那是在说螺栓拧紧时允许差多少。题目问的是仪器本身测得准不准。Hybrid 这次给出了仪器精度要求，用文件第 10 页的 5.6.2 条可以复查。评判答案时，我因此分开问两次：引用支持这句话吗？这句话答中了题目吗？

**English**

In frozen test question forty-one, the reader asks for the precision of the torque instrument in the 2020 edition of TB/T 2074. Dense returned allowable assembly torque errors. Its cited passage really does discuss those errors. A student following that citation would nevertheless learn how much the assembly torque may vary, while still missing the instrument specification. In this case Hybrid returned the requested precision. We can check it on PDF file page ten, clause 5.6.2. This is why the evaluation asks separately whether a citation supports the claim and whether the claim answers the question.

## 第 06 页　Part 02 • From question to page

中文 1:50–1:54　|　English 1:53–1:56

**中文**

接下来，把同一道题放进实际系统。

**English**

Now let us trace that question through the system.

## 第 07 页　How a question reaches its source

中文 1:54–2:37　|　English 1:56–2:39

指图动作　顺着上排文档与下排提问的箭头移动。 中文留 5 秒，英文留 0 秒。

**中文**

入库时，我把获准使用的 PDF 或 Word 拆成可检索的片段，每段都带标准号、年份和原始位置。用户提问后先确定要查哪份文件，再从候选中找最相关的五段。Evidence Gate 用词项覆盖和原始余弦相似度筛选材料，DeepSeek 根据保留下来的证据组织答案，程序还会核对引用编号和摘录。读者最后在 Streamlit 里点回原页。任何一步走偏，都可能出现刚才那种有出处却答错对象的答案。

**English**

When a permitted PDF or Word document enters the system, its passages keep the standard number, edition and original location. A question first narrows the search to the requested document. A retriever ranks up to five passages. The Evidence Gate uses word coverage or raw cosine similarity to screen them. DeepSeek then drafts an answer from the remaining evidence. The software checks each citation number and quoted span before showing the answer in Streamlit. The reader can go back to the PDF page or the Word paragraph or table row. Each step can be inspected when something goes wrong.

## 第 08 页　The reader can open the cited page

中文 2:37–3:13　|　English 2:39–3:16

指图动作　指出界面里的来源 1 和下方 PDF 页码。 中文留 5 秒，英文留 2 秒。

**中文**

这里是本机真实界面。上面保留用户问法，中间是带来源编号的回答，下面能展开证据并打开 PDF。在这次复核里，我实际走通了在线生成、展开来源和打开原页。现场即使网络临时有问题，也能用保存的同一轮画面带大家看到证据落在哪里。这个界面用于资料查询；工程认证和运营决策需要相应的专业程序。

**English**

This is the local interface used in the midterm check. The reader can see the original question, the answer and the numbered sources. Opening a source leads to the evidence and the original PDF page. I checked that route with a real model call. The same screens are saved for an offline demonstration. For a student reading a standard, the practical benefit is being able to inspect the source without repeating the entire search. The application is intended for learning and document consultation.

## 第 09 页　Part 03 • What the experiments show

中文 3:13–3:19　|　English 3:16–3:21

**中文**

系统能运行之后，还要检验每个模块到底贡献了什么。

**English**

A working interface leaves a research question: which parts actually helped?

## 第 10 页　One benchmark tests three questions

中文 3:19–4:04　|　English 3:21–4:09

指图动作　指 20／80 划分，再指 80 × 5。 中文留 3 秒，英文留 0 秒。

**中文**

三个问题分别是：关键词和语义结合以后更容易找到依据吗？检查年份能减少错版吗？先筛证据能减少无支持回答吗？我用了 100 道题。20 道开发题用来选参数，然后冻结设置。剩下的 80 道题里，64 道可回答，16 道应拒答或澄清。相同的 80 题跑五组，所以是 400 个首次结果。前三组只换检索方式，后两组从 Hybrid 各关掉一个检查。失败的首次也保留，避免挑出好看的答案再算成绩。

**English**

Three questions guide the study. Does combining word and meaning improve retrieval? Does checking editions reduce answers from the wrong year? Does screening evidence reduce unsupported answers at an acceptable refusal cost? Twenty development questions selected the settings. The fixed test set then contained sixty-four answerable questions and sixteen that needed a refusal or clarification. All eighty went through five configurations, giving four hundred first attempts. Three configurations change the retriever. The other two switch off one Hybrid safeguard at a time. First-attempt failures stay in the analysis. Recovery attempts have their own record.

## 第 11 页　BM25 led on the frozen questions

中文 4:04–4:55　|　English 4:09–5:03

指图动作　依次指三根条，最后指单列的 9/12。 中文留 4 秒，英文留 2 秒。

**中文**

先看检索。前五段中有指定依据就算命中。64 道可回答题里，BM25 命中 62 道，Dense 49 道，Hybrid 61 道。混合检索比纯语义多找回 12 道，和关键词基线相比少一道。因此当前默认用 BM25。回到刚才的例子，Hybrid 能救回一道题，不能据此说它总体最好。为了解这条建议的边界，我又从原题集没覆盖的四份资料预先指定了 12 个位置，BM25 找到 9 个。有一题的术语和释义落在不同 Word 段落。这提示下一步应看证据是怎么切开的。

**English**

For retrieval, a hit means that the designated evidence appears in the first five passages. Out of sixty-four answerable questions, BM25 found sixty-two, Dense forty-nine, and Hybrid sixty-one. Hybrid recovered twelve more than Dense but one fewer than BM25. That supports using BM25 as the default for this collection. The torque example illustrates one Hybrid success, while the overall comparison tells us how common that success was. I also fixed twelve new targets in four previously untested documents. BM25 located nine. One missed definition sits in a separate Word paragraph from the term. That gives us a concrete reason to examine how passages are split.

## 第 12 页　Edition and evidence checks have different limits

中文 4:55–5:52　|　English 5:03–5:58

指图动作　先指两组同分的分母，再指下方的两项诊断。 中文留 6 秒，英文留 2 秒。

**中文**

冻结库里每个系列只有一个可用年份，版本检查开关两组都是 0/68 错版。后来从本地找到两份旧扫描件，把两个系列的 2010 和 2020 版封面和引用页对上。在单独的小测试里，问同一个书目信息、只换版次，开检查 8 次都把目标排第一，关闭时是 2 次。这是检索结果。再看门控：正式实验的 370 段候选被筛到 348 段，变化集中在 5 道题。最终两组仍各有一个无支持回答，都是 14/16 合理拒答、0/64 误拒答。门控会改变材料，但它无法判断一句话是否回答了正确对象。

**English**

The frozen corpus contained one admitted edition per family. Both settings produced zero wrong-edition answers in sixty-eight eligible requests. I later checked two older scans against both 2020 originals. In a separate eight-question check of bibliographic facts, the requested source card came first eight times with the year filter and twice without it. Those are retrieval observations. For the Evidence Gate, five frozen questions accounted for a reduction from 370 candidate passages to 348. Both settings still produced one unsupported answer in eighty, fourteen appropriate refusals in sixteen and zero false refusals in sixty-four. The gate changed the evidence but showed no incremental benefit on those final measures.

## 第 13 页　Part 04 • Progress and next checks

中文 5:52–5:57　|　English 5:58–6:03

**中文**

最后看一个已经能复现、也已经改过的问题。

**English**

One reproducible failure led to a specific software change.

## 第 14 页　An ambiguous follow-up now asks for a choice

中文 5:57–6:38　|　English 6:03–6:47

指图动作　指向界面要求选择标准的原话。 中文留 4 秒，英文留 1 秒。

**中文**

上一轮同时提到两份标准，再问“那该标准的最小长度呢”，人也得先确认指哪一本。归档系统却从其中一本展开了长度表格。现在程序会先列出两个标准，请用户选择；用户回复“后者”或明确的编号后，会带着原来的问题继续。两份都要比较时也能保留两份。现场界面和回归都检查了这些路径。这次修复改善的是工程行为，之前那次回答和它的失分完整保存在正式记录中。

**English**

After a discussion of two standards, test question seventy-nine asked about the minimum length in that standard. The archived system supplied values from one document although the reference was ambiguous. The revised interface now lists the possible standards and asks which one the reader means. A short selection resumes the pending question. An explicit request to compare both still uses both. The checks cover clarification, selection and continuing the conversation. The archived failure stays in the original score, so we can show precisely what prompted the change and what the new software now does.

## 第 15 页　What remains before the final defence

中文 6:38–7:27　|　English 6:47–7:30

指图动作　指出 W24 以及下方第一项独立复核。 中文留 3 秒，英文留 0 秒。

**中文**

和开题计划对照，资料、原型、参数冻结和五组首次实验都有可复算的记录。从中期到结题，还有三项直接影响结论可信度的工作。第一，请独立评阅者对一组答案连同原页复核，比较分歧。第二，把真实版对的小测试扩展到更多正文条款，并核对扫描页。第三，把遗漏释义、文字提取偏差、指代不清这些失败写成可重现的案例。正式结果里可答题来自五份 PDF，这个覆盖局限和评分者身份会一并写入报告，便于老师判断结论能推广多远。

**English**

Against the proposal, the corpus, integrated system, frozen settings and five primary runs now have reproducible records. Three tasks matter most before the final defence. I would seek independent review of a sample against its original pages, extend the edition check from bibliographic facts to substantive clauses, and document how paragraph boundaries and imperfect PDF text affect retrieval. The sixty-four answerable test questions came from five PDFs, and the same assistant workflow helped prepare and score the benchmark. These limits are visible in the report so that the panel can judge how far the findings extend.

## 第 16 页　Questions

中文 7:27–7:38　|　English 7:30–7:42

**中文**

这项研究让读者能从一句回答走回指定版本的原文，也让我们能看清它在哪一步答错。谢谢各位老师，欢迎提问。

**English**

A reader can trace the answer back to the requested source, and we can trace a failure back to the step that caused it. Thank you. I welcome your questions.

## 第 17 页　Controlled comparisons and denominators

备份页，按评委提问使用。

**中文**

B1、B2、B3 分别使用关键词、语义和混合检索。A1 保留系列约束。A2 保留提示词、引用校验与错误处理。只有分母相同且评价对象相同的指标可以直接对读。

**English**

B1, B2 and B3 change the retriever. A1 retains family filtering. A2 retains prompting, citation validation and error handling. Read each result against its own denominator.

## 第 18 页　Hybrid scoring and the Evidence Gate

备份页，按评委提问使用。

**中文**

按查询在可选块中分别归一化词面分和语义分，开发集从三个候选权重中选中 0.50。门控使用覆盖率或原始余弦。归一化的排序分数不会进入余弦阈值判断。

**English**

The two ranking scores are normalised over eligible chunks for each query. Development data selected the weight. The gate instead reads coverage or the raw cosine score. Source checking judges semantic support.

## 第 19 页　What changed between the two editions?

备份页，按评委提问使用。

**中文**

两对扫描件和新版原件都已核对。2073 的两版引用了不同年份的普通螺纹公差标准。2074 的两版列出的拉伸试验标准编号也不同。八张卡都能定位到封面或规范性引用文件页。

**English**

The two 2073 editions list different years for the thread-tolerance reference. The two 2074 editions list different tensile-test identifiers. Each of the eight cards points to a PDF cover or normative references page.

## 第 20 页　Sources, scoring and reproducibility

备份页，按评委提问使用。

**中文**

正式实验保留 400 个首次记录。296 个匿名输出元组映射回这些记录，恢复尝试单列。制题和评分共用助手原文核查流程，目前还没有独立专家一致性数据。照片作者、许可和实验文件入口列在配套材料里。

**English**

The study retains four hundred first attempts, mapped to 296 blinded output tuples. Recovery attempts are separate. The shared source-review workflow limits reviewer independence. The package includes the image credit and paths to the measured records.
