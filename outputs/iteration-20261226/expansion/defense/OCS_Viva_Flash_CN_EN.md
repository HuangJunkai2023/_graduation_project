# Leeds Viva中英对照讲稿

主讲到第 20 页，英文按空格计约 883 词。练习时长 8:00，不含备答。以本人排练计时为准。

十二月 Flash 实验独立于十一月首次实验。系统采用了更新后的展示检查，所有语义判分均待本人复核。

放映时可输入页码再按 Enter 跳转到隐藏页。第 16 页讲系统对照，28–30 页备答。

## 01　A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field　0:00–0:16

Good morning. I am Junkai Huang. My project asks a practical question about overhead contact system standards. If a search finds the right page, can the reader trust the answer?

各位老师好，我是黄俊凯。我的项目研究接触网标准问答。我想从一个很实际的问题开始。系统已经找到正确的那一页，读者就可以相信答案了吗？

依据　Signed project title and proposal, p. 1

## 02　Contents　0:16–0:26

I will show a failure, explain how I measured it, and discuss which safeguards helped and where they fell short.

我先讲一个真实的失败案例，再讲如何做对照实验，最后说明哪些保护措施有作用，哪些地方仍然会出错。

依据　Project report, Sections II–V

## 03　System and scope　0:26–0:31

First, consider two requirements on the same page.

第一部分，先看同一页里的两条要求。

依据　TB/T 2180–2018, file p. 8

## 04　The same number can describe two devices　0:31–1:01

Question fifty asks about the wire shifting device. The specified minimum is six hundred millimetres on each side. A nearby clause for a lifting and shifting device uses a strict inequality. The Hybrid answer included both statements. The extra one changes what happens exactly at the boundary. Checking the number and the page alone would miss this error.

第 050 题问导线拨线装置。左右两侧的下限均包含 600 毫米。同一页还有抬拨线装置，另一条款要求严格大于这个数。Hybrid 的回答把两条都写进去了。恰好等于边界时，两个判定不同。若只检查页码和数字，就会放过错误。

依据　Test 050, B3. TB/T 2180–2018, file p. 8. Context photo by AlexHe34, Wikimedia Commons, CC BY-SA 3.0

## 05　The reader can resolve an ambiguous follow-up　1:01–1:30

This is the working Streamlit interface. After two standards have been mentioned, the user asks for the minimum length in that standard. There are two possible meanings. The system asks which standard the user means. Even after the reader chooses one, no usable passage survives in this example. Clarifying the request and finding sufficient evidence are separate steps.

这是实际运行的 Streamlit 界面。前面谈到两份标准，接着问“那该标准的最小长度呢”。这里的“该标准”指代不明，所以系统先让用户选择。即使选了其中一份，这个例子里仍然没有候选能通过门控。澄清问题和证据充足是两件事。

依据　Offline Chrome test · Context case 079 · Local BM25 · No generation request

## 06　Study design　1:30–1:35

I tested three decisions along this path.

第二部分，我把这条流程拆成三个可以检验的决定。

依据　Project report, Sections II–III

## 07　Three decisions determine what reaches the reader　1:35–2:07

The index holds twenty-five standards and 3,341 passages with vectors. First, the requested family and edition constrain the search. Second, BM25 matches terms, Dense compares vectors, and Hybrid combines their scores. Third, the gate screens the candidates. DeepSeek receives numbered evidence when permitted. The interface checks each quotation and opens the source page or Word paragraph for inspection.

库里有 25 份标准，3,341 个文本块及对应向量。先限定标准系列和版本，再由 BM25 匹配词项、Dense 比较向量或 Hybrid 融合两种分数。Evidence Gate 最后筛候选。只有获得许可时才把带编号的证据交给 DeepSeek。系统检查引文，读者能打开原 PDF 页或 Word 段落继续核对。

依据　PDF / DOCX ingestion · SQLite · BAAI/bge-m3 · DeepSeek Flash in the frozen study

## 08　Five configurations share the same 80 test questions　2:07–2:38

Twenty development questions fixed the weight and thresholds. I kept eighty separate for testing. The first three configurations change the ranker. A1 retains family filtering and removes the edition checks. A2 bypasses the gate while retaining the prompt and citation checks. This gives four hundred first attempts. Nine citation failures remain in that total, even when a later retry succeeded.

开发集用 20 题选权重和阈值，测试集另留 80 题。前三组换检索方法。A1 只关版本相关检查，仍限标准系列。A2 关门控，保留提示词和引文校验。共 400 个首次结果。其中 9 次引文失败仍保留，后来重试成功也不替换原结果。

依据　closing-v1 · A1 retains the family filter · A2 retains prompting, citation checks and error handling

## 09　How 400 attempts map to 296 grading records　2:38–3:13

A grade can be reused only for the same question, answer, claims, status and ordered evidence. Fifty-six repeated records cover a hundred and sixty attempts. The other two hundred and forty stand alone. The same software assistant prepared the questions and gave the preliminary grades with configuration names hidden. That can introduce shared bias. I therefore report answer quality as provisional, pending a separate student review.

只有同一题的冻结信息、答案、主张、状态和有序证据都相同，才能共用一次评分。56 条重复记录对应 160 次，另 240 条各对应一次，因此是 296 条。制题和初评用了同一软件助手，虽然隐藏了配置名，仍可能存在共同偏差。涉及语义的分数都标为初评，等本人另行逐项复核。

依据　grading_audit.json and PROTOCOL_ADJUSTMENT.md. The intended manual procedure has not been completed.

## 10　Results and limitations　3:13–3:18

The strongest result depends on how the question is asked.

第三部分，最值得注意的是问法会影响检索表现。

依据　Project report, Section IV

## 11　RQ1   Hybrid beat Dense on the main test　3:18–3:51

Recall at five asks whether a designated passage appeared among the first five candidates, before the gate. Hybrid found sixty-one of sixty-four targets. That is twelve more than Dense and one fewer than BM25. The paired intervals tell the same story. Every answerable question already identified the standard and year, sometimes through the dialogue. Exact wording had a strong starting point.

Recall@5 看的是门控前五个候选里有没有指定证据。Hybrid 命中 61 道，比 Dense 多 12 道，比 BM25 少 1 道。配对区间也支持这个判断。64 道可答题都知道标准号和年版，有些来自上文。这给精确匹配创造了很有利的条件。

依据　64 answerable questions · 50 test groups · Paired bootstrap, 2,000 resamples · Seed 3801

## 12　Removing identifiers changed the comparison　3:51–4:26

I then tested twelve facts four ways, using technical or everyday wording, with or without an identifier. In the bottom row, BM25 found two targets, Dense eight and Hybrid nine. Across the forty-eight questions Hybrid had the most hits, but Dense placed hits slightly higher on average. The same facts recur in every row. This small diagnostic motivates a further study with real user questions.

补充实验另选 12 个事实，每个事实有专业和口语两种问法，再分别带或不带标准号和年版。请看最后一行。不带编号的口语题里，三种方法分别命中 2、8、9 道。总命中量 Hybrid 领先，但 Dense 的平均倒数排名略高。四行反复使用同一组事实，后续还要用真实用户问题验证。

依据　26 Dec diagnostic · 12 purposively selected facts × 4 wordings · Retrieval only · No pooling with the main test

## 13　RQ2   A missing edition can be detected earlier　4:26–4:59

Both systems recorded zero wrong-edition answers in sixty-eight requests. Sixty-four editions were available and four were absent. With checking enabled, the four absent requests stopped before generation. Without the check, four extra model calls still produced no answer. No competing editions were indexed together. A separate clause lookup illustrates the value of year filtering but cannot establish a lower wrong-answer rate.

有明确版本的 68 道题中，64 道能找到所需版本，4 道缺版。两组错版作答都是零。开启检查会让缺版题提前停止。关闭后多调了四次模型，最后仍没给出答案。主库没有两个正式版本同时竞争，所以另外的条款定位实验只能说明检索层面，不能证明错版回答率已经下降。

依据　B3 vs A1 · 64 present + 4 absent · Separate 16-case BM25 clause lookup, no generation

## 14　RQ3   The gate saved four generation calls　4:59–5:33

For unanswerable questions, fifty candidate occurrences entered the gate. Twenty-two were removed. Four questions lost every candidate and avoided generation. Yet both systems produced one unsupported answer in eighty and fourteen justified stops in sixteen. Three correctness decisions differed, but all three had matching reconstructed inputs. Model variation remains an alternative explanation. I cannot attribute those differences to the gate.

不可答题共有 50 段次进入门控，去掉 22 段次，其中 4 题候选被全部清空，所以少调了 4 次生成。两组无依据作答都是 1/80，合理拒答或澄清都是 14/16。完整正确判定有三题不同，但这三题重建的模型输入相同，不能排除模型波动，因此不能把差异归因于门控。

依据　B3 vs A2 · Answerable candidates retained 320/320 · Unsupported answers and stops use provisional grades

## 15　A length cannot answer a question about mass　5:33–6:05

The same passage can answer one question and fail another. It gives a specimen length. On the right, the user asks about mass, and the model repeats the length. A later display check catches this example. It helped shape the fix, so a fresh comparison matters. What does the full system add to Flash?

同一段话能答左边的问题，却答不了右边的问题。原文给了试样的长度，右边问质量，模型却重复了长度。后来的展示检查能发现这处错误，但这个例子本身参与了规则修改。所以还要另做比较，看看完整系统跟直接问 Flash 到底差在哪。

依据　G4S and G4I · TB/T 2809–2017, paragraph 198 · Two different questions · Replay of the same saved drafts

## 16　Flash alone and the full system　6:05–6:45

In December, I tested both systems on the same sixty-four answerable questions. Without documents or a citation requirement, Flash gave six complete answers. The full system gave fifty-two. In forty-eight of those, the citations supported every claim. The prompts and checks also differed, so we can only compare the whole systems. The same assistant wrote the questions and scored the answers. Human review is pending.

十二月，六十四道可答题都用同一个 Flash 模型来答。不给文档、也不要求引用时，有六道答全。用完整系统有五十二道。其中四十八道的每条主张还都能在引文里找到支持。两边的提示词和检查流程也有差别，所以只能比较两套完整做法。同一助手参与制题和初评，待本人逐条复核。

提示　和十一月的 57/64 分开讲。十二月采用更新后的展示检查，不能把五题之差全归因于代码改动。这里的 64 不含另外 16 道拒答或澄清题。

依据　December Flash supplement, pp. 1–2. E1 and E4–5, tables/breakdown.csv, all rows. B3 minus D0, tables/paired.csv, strict_complete. Scores remain provisional.

## 17　Conclusions and discussion　6:45–6:50

What should a reader take away from these findings?

第四部分，回到使用者能从这些结果中得到什么。

依据　Project report, Section V

## 18　Stricter checks can also hide useful answers　6:50–7:22

The archived Hybrid outputs include sixty-two answers to answerable questions and two partial responses to ambiguous questions. The new screen would hold twelve outputs, nine previously graded correct. On the right, a separate Flash replay shows why an uncertain sign sends the reader back to the page. Counting holds alone cannot tell us how often they help.

64 条 Hybrid 存档输出里，62 条来自可答题，2 条是歧义题的部分回答。新版检查会拦下 12 条，其中 9 条原先初评正确。右侧另用十二月 Flash 的回放解释符号不清时为何需要看原页。还要检查有多少有用答案也被挡住了。

依据　Display replay · 62 answerable + 2 ambiguous · 11 + 1 holds · See tables/display-population.csv and E1 test-041.B3.1

## 19　What the current evidence supports　7:22–7:52

The main contribution is a trace from a question to the exact passage and the decision to answer. BM25 is a reasonable local default for well-specified searches. Hybrid merits further tests on everyday language. Edition checks and the gate reduced avoidable calls in these cases. A stronger study needs competing full editions, new user questions and verification against the originals.

主要成果是把提问、证据位置和回答决定连成可以核查的一条线。范围明确时，BM25 适合作为本地默认。口语表达值得进一步试 Hybrid。版本检查和门控在这些案例里都省下了调用。下一步需要真实双版本材料、独立的新问题和逐项原文核验。

依据　Current scope · Document study and consultation · No certification or operational decisions

## 20　Questions and discussion　7:52–8:00

Thank you. I would be happy to trace any of these cases back to its source.

谢谢各位老师。欢迎提问，也可以指定一个案例，一起追溯到原始证据。

依据　Viva discussion

## 21　First attempts and scoring denominators　备答

The rows have different units. Recall and correctness use the sixty-four answerable items. Claim support uses the displayed claims of that configuration. A verification failure is retained in the test and cannot earn refusal credit.

各行统计单位不同。命中和正确性看 64 道可答题，引用支持按该组实际展示的主张计。校验失败仍留在首次结果中，不能得拒答分。

依据　closing-v1 · Numerators and denominators are taken from measured_results.json

## 22　Parameter selection used development data only　备答

All three weights tied on Recall and reciprocal rank on sixteen answerable development questions. The planned tie rule selected one half. Gate selection used twelve threshold pairs and 152 provisional passage labels. Retrieval rank and the gate use different forms of the cosine score.

开发集 16 道可答题上，三个权重在命中率和倒数排名上并列，所以按事先约定选择 0.50。门控比较 12 个阈值组合，依赖 152 个初始段落标签。检索融合用归一化分数，门控则用原始余弦。

依据　closing-v2 calibration · 20 development questions · No tuning on the 80 test questions

## 23　Why hits and correct answers can disagree　备答

Fifty-six Hybrid responses were both hits and provisionally correct. Five further hits lost credit. Item eight missed the designated passage but cited two other locations that jointly covered the facts. Counting a hit and judging an answer are different operations.

Hybrid 有 56 题既命中又初评正确，另有 5 题命中了但未获完整正确。第 008 题没有命中指定位置，却由另外两处合起来说明了必要事实，因此初评正确。检索命中与答案正确不能混成一项。

依据　B3 · Test 008 · TB/T 2074–2020 · File pp. 6, 8 and 14 · One reference location may be too narrow

## 24　Two cases that change the interpretation　备答

A speed-only rule would add one correct item to every arm. That sensitivity check leaves the ordering unchanged. For item fifty-nine, all five first attempts failed citation validation. A later response had a short quote. The original discarded drafts cannot establish an identical cause.

第 051 题若仅按速度范围来评，各组都加一题，排序不变。第 059 题在五组首次作答中都没通过引用校验。后来 Flash 中出现五个非空白字符的短引文，但原始失败草稿没有保留，不能由后来案例反推五次失败的具体原因。

依据　Sensitivity analysis only · 051 uses TB/T 2180–2018, file p. 9 · 059 compares November failures with December replay

## 25　Four controlled pairs separate three decisions　备答

The rows share a fixed passage within each pair. The gate accepted all eight. For the insufficient half, two drafts were model refusals. Later display checks held the other two for a device or quantity mismatch. One model response was shared when the two rules admitted identical evidence.

每一对共用一段。门控把 8 题全放行。4 个单段不足的情形中，2 个由模型拒答，另外 2 个由展示检查拦下。两个规则接收相同输入时共用一条草稿，因此没有 16 次独立生成。

依据　8 single-passage queries · 16 paired decisions · 8 model drafts · Assessment remains provisional

## 26　Latency, access and reproducibility　备答

These are median values across all eighty first attempts per arm, including early stops. Stage medians need not sum to the total median. The verification routine checks the original source hashes and reruns the statistics offline with the matching code.

这里是每组 80 个首次请求的中位数，提前停止也计算在内。各阶段的中位数不能直接相加得到总时延中位数。复算会核对原件指纹，并用各自当时的代码在断网条件下核验。

依据　Measured latency in ms · All first attempts · Controlled source and vector snapshots remain on the authorised machine

## 27　Sources and further reading　备答

The project uses established retrieval and citation methods. The contribution lies in tracing the decisions in this particular standards task. The written report gives full references and the local evidence tables identify the corresponding tests.

项目使用已有检索和引用方法。贡献在于对接触网标准问答的决策过程进行可核验的拆解。完整文献见英文报告，实验对应关系见本地数据表。

依据　Reference numbers match the final report review draft · The photo on slide 4 is credited on that slide

## 28　Which checks changed the outcome?　备答

The search results did not make Hybrid the best method on these questions. BM25 found one more target. Removing the edition check sent material from a different year on four requests, but Flash still declined them. Removing the gate added four calls. Complete answers fell from fifty-two to fifty-one. Flash received identical inputs on all sixty-four answerable questions, so that difference cannot establish a gate effect.

先把三件事分开。指定标准和年份以后，BM25 比 Hybrid 多找中一道。关掉年版检查后，有四次把其他年份的材料发给模型，但模型都拒答了。关掉门控则多调用四次，答全数从五十二变成五十一。六十四道可答题在门控开关两侧的生成输入完全相同，差的一道题不能归功于门控。

提示　A1 仍限制标准系列。A2 保留提示词、引文和异常检查。四次指的是两组各自相对 B3 的变化，不能相加当成一个配置的收益。

依据　December Flash supplement, p. 2. E1–2, tables/breakdown.csv and tables/mechanisms.csv. The 68 specified requests include four absent editions.

## 29　Can related text answer the question?　备答

I gave Flash three versions of the evidence for each of eight questions. With only a related passage, the gate would admit seven of the eight distractors, yet Flash declined all eight. The same question triggered a hold twice, once in each condition with the target passage. Both drafts preserved the requested limit, but neither reached the reader. Both scored zero.

每题分别只给正确段落、同时给正确段落和干扰段、只给干扰段。只给干扰段时，八段里有七段达到门控阈值，但 Flash 八次都拒答。两个装置都写到六百毫米。对同一道题，只给正确段落和同时给两段时，各有一次暂缓展示。两份草稿都保留了目标边界，但用户没看到，所以这两次都计零分。

提示　实验直接指定送给模型的证据，旁路门控。七条是离线判断会放行，不能把模型自己拒答说成门控拦住。

依据　December Flash supplement, p. 3. E6, tables/fixed_evidence.csv. Diagnostic d01 and TB/T 2180–2018, PDF file p. 8, clauses 4.10.5 and 4.10.11.2.

## 30　How stable is the comparison?　备答

We repeated twenty questions with unchanged inputs. The system met the complete-answer rule on the same eighteen questions every round, and held the other two every time. The wording still varied. Dropping one document’s questions at a time left a substantial difference, but this does not remove the risk of shared grading bias.

二十道题各问五轮，完整系统每次都是同样十八道答全，另外两道每次都被暂缓展示。分数相同不代表措辞不变。再按文档轮流排除对应题目，差距仍然存在。这个分析可以看少数文档的影响，不能排除同一助手出题和评分带来的偏差。

提示　五轮包含第一次。逐份排除只重算已评分的题目，检索库保持不变。区间只衡量这批题的变化，没有考虑评分误差。

依据　December Flash supplement, pp. 1 and 3. E3, tables/repeat.csv. Post-hoc question exclusions, tables/robustness.json. The paired bootstrap uses 36 groups and 2,000 draws with seed 3801.
