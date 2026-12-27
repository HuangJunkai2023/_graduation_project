# 交大中期答辩中英对照讲稿

主讲到第 8 页，英文按空格计约 462 词。练习时长 4:35，不含备答。以本人排练计时为准。

十二月 Flash 实验独立于十一月首次实验。系统采用了更新后的展示检查，所有语义判分均待本人复核。

放映时可输入页码再按 Enter 跳转到隐藏页。第 14 页回答为什么不直接问模型，第 15 页说明消融，第 16 页看干扰测试，第 17 页说明重复性和评分限制。

## 01　Midterm presentation　0:00–0:16

Good morning. I’m Junkai Huang. First, I’ll show you how my system answers questions about railway overhead line standards. Then I’ll explain how I tested it.

各位老师好，我是黄俊凯。下面我先通过一个实例，展示我开发的接触网标准问答系统是怎么回答问题的。接着，我会介绍我是怎么测试这套系统的。

提示　说完 First 稍作停顿。说完测试安排就翻页，下一页直接展示系统。下午场改用 Good afternoon。

依据　Project title and objectives. ELEC3801 Project Proposal Form, pp. 1–2. SWJTU presentation template, cover.

## 02　A working system for 25 standards　0:16–0:44

My system now searches twenty-five standards. Here’s an example. How should I tighten a bolt? The green answer says to apply torque slowly and check for damage. The citation takes us to page six. Both instructions are there. Does a correct citation guarantee a correct answer?

目前，这套系统已经能检索二十五份标准。拿屏幕上这道题来说，做紧固力矩试验时，螺栓该怎么拧？请看绿色的回答，它说要缓慢施加力矩，还要检查有没有破损。点开引用，就能看到下方 PDF 第六页的原文，这两点都能核实。那么，引用找对了，答案就一定对吗？

提示　先指上方问题，再指绿色回答和下方第 3.4 条。问完最后一句，停半拍再翻页。右侧是英文节译。截图来自 12 月 26 日 Flash 回放。

依据　TB/T 2074-2020, clause 3.4, PDF p. 6 (printed p. 2). 26 Dec Flash replay, test-003. Corpus manifest and closing-v1 index. English wording summarises the Chinese text.

## 03　When a symbol needs a second look　0:44–1:31

How accurate must the tester be? The PDF says “better than plus or minus three percent”. In November, Flash got it right. But look at the sign. During text extraction, it became a Chinese character. My new check compared the saved answer with that faulty text. The symbols didn’t match, so it blocked a correct answer. In a separate December replay, the warning tells readers to check the PDF. Of twelve replies blocked overall, nine had initially been marked correct.

同一个试验，再问扭矩测试仪要多准。原文要求“精度优于正负百分之三”。十一月，Flash 答对了。可大家看这个正负号，程序提取文字时，把它读成了汉字“士”。后来我加了一道检查，拿保存的答案和提取出的文字核对。偏偏这份文字已经读错了。符号对不上，正确答案也被拦住了。右边是十二月另一次回放，提示读者去核对原件。整套检查一共暂缓了十二条回复，其中九条原本初评正确。

提示　指上方原文、左侧两个符号、右侧提示，最后看底栏。复检直接用 11 月的 Flash 存档，右图是 12 月 26 日独立运行的 Flash 回放。64 份曾展示的回复含 62 份可答题回复和 2 份不可答题的部分回复。

依据　TB/T 2074-2020, clause 5.6.2, PDF p. 10. Archived B3 test-041 and display-population.csv. Later checks on 64 displayed replies flagged 7 symbol, 3 quantity, 1 range and 1 device issue. The Flash screenshot is from the separate 26 December E1 run, test-041.B3.1.

## 04　Five ways to answer the same 80 questions　1:31–2:09

What does Flash see before it answers? Each row uses the same eighty questions. B1 matches words. B2 matches meaning. B3, in blue, combines both. It checks the requested year and screens passages for relevance. A1 allows any year of the same standard. A2 skips screening but keeps the year check. The same AI wrote the questions and graded the answers, so scores are provisional.

在 Flash 回答之前，它能读到哪些段落？表里每一行跑的都是同样的八十道题。B1 按关键词找，B2 按意思找，蓝色的 B3 把两种分数合起来。它还会核对指定年份，筛掉相关性不足的段落。和 B3 相比，A1 仍限同一标准，但哪一版都可以查。A2 只跳过相关性筛选，年份照查。出题和评分用的是同一个 AI 助手，所以分数还要复核。

提示　横着指 B3，再指两个橙格。以 TB/T 2074-2020 为例，A1 认 2074，不限 2020。A2 仍限 2020，保留提示词和引用校验。20 题选参数，另外 80 题各跑 5 次，共 400 次首次运行，含 9 次引用失败。

依据　Proposal, pp. 2–3, O3–O4. closing-v1 manifest, calibration.json and first-attempt results. grading_audit.json. A1 retains family filtering. A2 retains the prompt, citation checks and error handling.

## 05　RQ1    Which search found the right passage?　2:09–2:48

Back to the tester. I split Chinese into words with Jieba. BM25 favours rare matches like “accuracy”. BGE-M3 turns questions and passages into vectors. Dense compares their directions using cosine similarity. It picked torque tolerance. Hybrid averaged both scaled scores and put accuracy first. BM25 led by one hit on the main test. Hybrid led on twelve everyday questions from other standards.

回到测试仪这道题。我用结巴把中文切成词。像“精度”这样较少见的词，匹配上时，BM25 给的分更高。BGE-M3 把问题和段落变成向量，Dense 用余弦相似度比较向量的方向。这次它把扭矩允许误差排到了第一。Hybrid 先把两种分数各自缩放到零到一，再取平均，排第一的就成了测试仪精度。主测试里 BM25 多命中一道。另选其他标准的十二道口语题，Hybrid 领先。

提示　指第一名的单位，% 对应仪器精度，N·m 对应扭矩误差。下图看正确段落能否进前五，在门控前统计。左图 62 比 61，右图 9 比 2。两批题的标准和问法都不同。

依据　closing-v1, test-041, B1/B2/B3 retrieved_sources before the gate. TB/T 2074-2020, PDF p. 10. ocs_qa/preprocessing.py and retrieval.py. November measured_results.json, Recall@5. December rankings.csv, 12 open-plain queries. See slide 10 for the same facts across four wordings.

## 06　RQ2    Did filtering prevent wrong-edition answers?　2:48–3:28

Next, why were there no wrong-edition answers? Only one edition per standard was searchable. The filter stopped four requests for missing editions. Without it, Flash declined all four anyway. I then tested excerpts from two editions. Here, one clause number refers to different tests. Filtering put the requested fatigue test first. This shows better retrieval. Its effect on answers remains unclear.

第二，为什么开关版本过滤，错版回答都是零？主库里每个系列只有一个版本可以检索。四次请求的版本没收录，开着过滤时，系统提前拦住了。关掉过滤，Flash 也都拒答了。于是我把两个版本的节选放到一起检索。同样的条款号，两版讲的却是不同试验。开了过滤，所问的吊弦疲劳试验才排到第一。这一组只测了条文定位，还不能说明错版回答会减少。

提示　先指左侧 0/68，再指右侧第 3.8 条。左侧含 64 次有对应版和 4 次缺版。右图首位正确从 13/16 到 16/16，只测条文检索。

依据　editions.csv, B3 and A1. clause_result.json, identifier_prefix, E2020. TB/T 2073 and 2074 (2010 and 2020), 8 topics and 16 queries. Text without identifiers yielded 8/16 versus 16/16 with eight top-score ties before filtering.

## 07　RQ3    Did screening reduce unsupported answers?　3:28–4:04

Finally, the Evidence Gate skips generation if no passage looks relevant. It saved four calls on questions like tomorrow’s weather. Yet both settings made the same mistake. The reader asked about the device in green. Exactly six hundred millimetres is enough. The answer added the red rule requiring more than six hundred. It looked relevant, but it covered another device on the same page.

最后看证据门控。如果没有一段内容看起来相关，系统就不生成答案。遇到问明天天气这类问题，它一共省了四次调用。可门控开着和关着，系统都犯了同一个错。读者问的是绿色这台装置，恰好六百毫米就符合要求。回答却又加上了红色那条规定，必须大于六百。两段文字看起来都相关，第二段说的却是同一页上的另一种装置。

提示　先指 70 和 74，再指 ≥ 与 >。绿字对应导线拨线装置，红字对应抬拨线装置。072–075 是检索后停止，和缺版的 065–068 不重叠。

依据　TB/T 2180-2018, PDF p. 8, clauses 4.10.5 and 4.10.11.2. B3 and A2 test-050. analysis.json, generated_slots. First attempts and provisional support grades. Fixed-list replay appears on slide 11.

## 08　What the tests show and what remains　4:04–4:35

So the right page alone isn’t enough. We still need to check each symbol and ask which device the rule covers. By week twenty, I plan to check all one hundred questions against the originals. Identical results on the same question share a grade, leaving two hundred and ninety-six records to rescore. I’ll report any changes. Thank you.

回到开头的问题，光是页码对了，还不够。我们还得核对符号有没有读错，条款说的到底是哪一种装置。我计划到第二十周，逐题对照原文核查一百道题。同一道题上，回答和证据等完全一致的结果共用一次评分，所以我需要重评二百九十六条记录。我会把复核对结论的影响写进报告。谢谢各位老师。

提示　指向右栏，强调复核是计划。第 21 周准备初稿和视频，第 24 周终检提交。在本页停留，问答时按问题打开对应备答页。

依据　Proposal O3–O5, grading_audit.json and the single-student retrospective review plan. No completed personal scoring or independent second review is claimed.

## 09　How the current system works　备答

Take the bolt question. Before anyone asks it, I’ve already split the standards into passages and saved the edition and page for each one. When the question comes in, my system checks the edition, ranks the passages and screens the top five. DeepSeek writes from the passages that pass. My program then checks the citations. The newer version also checks quantities. The reader can open the page and verify the wording. The Flash build passed 252 tests in a clean environment.

还用拧螺栓这道题举例。在读者提问之前，我已经把标准拆成一段段文字，给每段记下版本和原页。提问时，系统先核对版本，再给段落排序，筛选前五段。DeepSeek 根据通过筛选的段落写答案。系统随后检查引用，新版还会核对量值。读者能点开原页逐字确认。Flash 版在全新环境中通过了 252 项测试。

提示　被问到系统怎么跑时，按左、中、右三列讲。问到追问时补充，若上文有两本标准，“该标准”指向不清，系统会先请读者选一本。程序测试通过和整题答对要分开说。

依据　OCS QA 0.2.0, documents.py, dialogue.py, retrieval.py, grounding.py and quantities.py. December interface. Proposal O1–O2. Flash build recorded in reproduce/clean-install.json.

## 10　How Hybrid combines the two scores　备答

For the tester question, I scaled the keyword and cosine scores separately from zero to one. At equal weights, the accuracy passage scored point eight seven three. Torque tolerance scored point eight five nine. That put accuracy first. All three weights tied on the development set, so I used the preset tie-break rule. Compare the last two rows. For the same twelve facts without identifiers, everyday wording cut keyword hits from ten to two. Hybrid went from ten to nine.

以测试仪这道题为例，我先在候选范围内把关键词分和余弦相似度分别缩放到零到一。各占一半时，仪器精度这段得 0.873，扭矩允许误差那段得 0.859，所以精度排在前面。三个权重在开发集上打平，我按预设规则选了 0.50。再看右下两行，同样十二个事实，都去掉编号和年份，只把问法换成口语，BM25 从十次命中降到两次，Hybrid 从十次降到九次。

提示　BM25 还考虑词频和段落长度。3,341 段中“精度”出现在 9 段，“试验”出现在 467 段。Dense 预存段落向量，提问时只编码问题。开发集先比 Recall@5，再比 MRR@5。表中分数先计算后取三位小数。

依据　closing-v1 corpus, Jieba document frequencies from preprocessing.tokens. B3 test-041, first two retrieved passages, bm25_normalized, dense_normalized and score. closing-v1 calibration.json, Recall@5 then MRR@5. December rankings.csv, 12 facts in four forms. The test set did not determine the weights.

## 11　What the Evidence Gate can filter　备答

The gate asks whether a passage is worth sending to the model. It passes if term coverage reaches twenty percent or if the raw cosine similarity reaches zero point five. BM25 only supplies the first signal. To isolate the gate, I kept the saved rankings fixed and applied the rule again. It kept twenty-eight of fifty passages on unanswerable questions. On the device question, all five passed. They looked relevant, but relevance alone couldn’t tell us which rule applied.

门控要判断的是，一段文字值不值得交给模型。词项覆盖率达到百分之二十，或者原始余弦相似度达到零点五，满足一个条件就放行。BM25 只有第一项。为了单看门控起了什么作用，我固定当时的候选顺序，再筛一遍。不可答题的五十个候选段次留下了二十八个。可是在那道装置题里，五段全过了。文字相关，还不足以判断哪条规定适用。

提示　问四次调用如何省下来时，说明 072–075 各去掉五段，076 去掉两段还剩三段。固定候选重放只做筛选，没有重新生成答案。

依据　closing-v1 calibration.json, 12 threshold pairs. Fixed-list replay, item_checks.json, B3 and A2. The saved rankings differed on tests 006 and 069. No new answers were generated.

## 12　First attempts and provisional scores　备答

All four hundred first attempts count. If two runs of the same question produced the same answer, claims and status, I also checked that the evidence matched in content and order. Only then could they share a grade. Two hundred and forty grades each cover one attempt. Another fifty-six cover the remaining one hundred and sixty. That’s why I have two hundred and ninety-six records to review. I’ll keep the original scores and report any disagreements.

四百次首次运行都算在内。同一道题跑两次，即使回答、主张和状态都一样，我还要核对证据的内容、位置和顺序。全部一致，才能共用一次评分。二百四十条评分各对应一次运行，另有五十六条覆盖剩下的一百六十次。这样就有二百九十六条记录需要我复核。我会保留初评，并报告每一处分歧。

提示　若问 B3 的三个数字，61/64 看检索命中，57/64 看整题初评正确，140/141 看有引用的主张得到支持。9 次首次引用失败照计，重试另存。本人看过原结果，复核属于事后自查。

依据　measured_results.json, configurations. grading_audit.json, 296 masked records. Frozen snapshot with ordered document, location and text comparisons. 534 claims checked in the record mapping. Nine retries excluded.

## 13　Flash and Pro on the same inputs　备答

The main experiment used Flash. To see what changed with a different model, I later gave Flash and Pro the same seventy inputs each. For the sixty-four answerable questions, Pro matched the target quotation in six more cases. The median time was about one and a quarter seconds for Flash and two seconds for Pro. A model can quote the right page and still apply the wrong rule, as we saw with the two devices. I can’t conclude that Pro was more accurate.

主实验用的是 Flash。后来为了单看换模型会怎样，我把同样的七十份输入分别交给 Flash 和 Pro。在六十四道可答题里，Pro 多命中了六次目标引文。Flash 生成耗时的中位数是 1.24 秒，Pro 是 2.01 秒。前面两台装置的例子已经说明，引用的页码对了，规则照样可能用错。所以我还不能说 Pro 答得更准。

提示　老师问换用另一个模型会怎样时再翻这页。左图分母是 64 道可答题，右图是每个模型各 70 次的耗时中位数。12 月的 140 次回放单列，未替换 11 月主实验。

依据　December paired_result.json, Flash and V4 Pro. Quotation match denominator 64. Generation latency in seconds. Separate from the November experiment.

## 14　Flash alone and the full system　备答

In December, I tested both systems on the same sixty-four answerable questions. Without documents or a citation requirement, Flash gave six complete answers. The full system gave fifty-two. In forty-eight of those, the citations supported every claim. The prompts and checks also differed, so we can only compare the whole systems. The same assistant wrote the questions and scored the answers. Human review is pending.

十二月，六十四道可答题都用同一个 Flash 模型来答。不给文档、也不要求引用时，有六道答全。用完整系统有五十二道。其中四十八道的每条主张还都能在引文里找到支持。两边的提示词和检查流程也有差别，所以只能比较两套完整做法。同一助手参与制题和初评，待本人逐条复核。

提示　和十一月的 57/64 分开讲。十二月采用更新后的展示检查，不能把五题之差全归因于代码改动。这里的 64 不含另外 16 道拒答或澄清题。

依据　December Flash supplement, pp. 1–2. E1 and E4–5, tables/breakdown.csv, all rows. B3 minus D0, tables/paired.csv, strict_complete. Scores remain provisional.

## 15　Which checks changed the outcome?　备答

The search results did not make Hybrid the best method on these questions. BM25 found one more target. Removing the edition check sent material from a different year on four requests, but Flash still declined them. Removing the gate added four calls. Complete answers fell from fifty-two to fifty-one. Flash received identical inputs on all sixty-four answerable questions, so that difference cannot establish a gate effect.

先把三件事分开。指定标准和年份以后，BM25 比 Hybrid 多找中一道。关掉年版检查后，有四次把其他年份的材料发给模型，但模型都拒答了。关掉门控则多调用四次，答全数从五十二变成五十一。六十四道可答题在门控开关两侧的生成输入完全相同，差的一道题不能归功于门控。

提示　A1 仍限制标准系列。A2 保留提示词、引文和异常检查。四次指的是两组各自相对 B3 的变化，不能相加当成一个配置的收益。

依据　December Flash supplement, p. 2. E1–2, tables/breakdown.csv and tables/mechanisms.csv. The 68 specified requests include four absent editions.

## 16　Can related text answer the question?　备答

I gave Flash three versions of the evidence for each of eight questions. With only a related passage, the gate would admit seven of the eight distractors, yet Flash declined all eight. The same question triggered a hold twice, once in each condition with the target passage. Both drafts preserved the requested limit, but neither reached the reader. Both scored zero.

每题分别只给正确段落、同时给正确段落和干扰段、只给干扰段。只给干扰段时，八段里有七段达到门控阈值，但 Flash 八次都拒答。两个装置都写到六百毫米。对同一道题，只给正确段落和同时给两段时，各有一次暂缓展示。两份草稿都保留了目标边界，但用户没看到，所以这两次都计零分。

提示　实验直接指定送给模型的证据，旁路门控。七条是离线判断会放行，不能把模型自己拒答说成门控拦住。

依据　December Flash supplement, p. 3. E6, tables/fixed_evidence.csv. Diagnostic d01 and TB/T 2180–2018, PDF file p. 8, clauses 4.10.5 and 4.10.11.2.

## 17　How stable is the comparison?　备答

We repeated twenty questions with unchanged inputs. The system met the complete-answer rule on the same eighteen questions every round, and held the other two every time. The wording still varied. Dropping one document’s questions at a time left a substantial difference, but this does not remove the risk of shared grading bias.

二十道题各问五轮，完整系统每次都是同样十八道答全，另外两道每次都被暂缓展示。分数相同不代表措辞不变。再按文档轮流排除对应题目，差距仍然存在。这个分析可以看少数文档的影响，不能排除同一助手出题和评分带来的偏差。

提示　五轮包含第一次。逐份排除只重算已评分的题目，检索库保持不变。区间只衡量这批题的变化，没有考虑评分误差。

依据　December Flash supplement, pp. 1 and 3. E3, tables/repeat.csv. Post-hoc question exclusions, tables/robustness.json. The paired bootstrap uses 36 groups and 2,000 draws with seed 3801.
