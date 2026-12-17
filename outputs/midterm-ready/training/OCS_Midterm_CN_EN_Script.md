# 中期答辩中英文逐页讲稿 · 正式版

排练以中文为主，英文用于临时切换。按本机合成语音及操作留白，中文 7:29，英文 7:30。时长来自合成语音排练，个人语速会有差异。

打开同一份 PowerPoint，在「幻灯片放映 → 自定义幻灯片放映」选择 Full briefing。第 17 页结束主讲，随后按问题打开备份页。

时间为从开始算起的累计钟点，页码均对应主文件。

## 第 01 页　Midterm defence

中文 0:00–0:20　|　English 0:00–0:18

指图动作　看评委，问完停顿。 中文留 0 秒，英文留 0 秒。

**脱稿提示**　标准对，页码对，答案呢？

**中文**

各位老师好，我是黄俊凯，指导老师是黄德青教授。我的课题是基于大模型的接触网领域智能问答系统研究。想先请大家判断一个问题。如果模型引用的标准和页码都对，答案就一定可信吗？

**English**

Good morning. I am Junkai Huang, supervised by Professor Deqing Huang. Suppose an answer cites the right standard and even the right page. How much can we trust it? I will show you what happened in a test of that question.

**预判追问 01**　这个系统到底帮谁做什么？

**依据**　Proposal §1, research aim

## 第 02 页　Contents

中文 0:20–0:29　|　English 0:18–0:24

指图动作　顺着四个标题点一次。 中文留 0 秒，英文留 0 秒。

**脱稿提示**　例子，系统，对照，下一步

**中文**

我先从一道试验题说起，再沿着这个问题看系统怎么运行，最后汇报三组对照结果和中期以后的安排。

**English**

I will trace one mistake through the system, compare the results and explain what still needs checking.

**预判追问 13**　这个阶段实际完成了什么？

**依据**　Proposal §1, RQ1–RQ3

## 第 03 页　A question about accuracy

中文 0:29–0:34　|　English 0:24–0:28

指图动作　直接翻到下一页。 中文留 0 秒，英文留 0 秒。

**脱稿提示**　哪个量

**中文**

先请大家留意，题目问的到底是哪个量。

**English**

Let me show you why a reader could easily miss this error.

**预判追问 22**　第四十一题答对了为什么还拦截？

**依据**　November test 041

## 第 04 页　How precise must the instrument be?

中文 0:34–1:03　|　English 0:28–0:59

指图动作　先指接触网，再指 Torque instrument。 中文留 4 秒，英文留 0 秒。

**脱稿提示**　试验，仪器，年份

**中文**

接触网给列车供电。查阅零部件试验标准时，读者常常需要核对具体要求。比如按这份二〇二〇版标准做紧固力矩试验，扭矩测试仪需要多精确？这里有个容易忽略的词，测试仪。系统服务于文档学习和查询，工程审批不在本项目范围内。

**English**

The support structure and wires in this photograph form part of the overhead contact system. A student reading a component standard might ask how accurate the torque instrument must be for a tightening test under the twenty twenty edition. It sounds like a request for a single number. To find it, we need the correct instrument, test and edition. The intended use is studying technical documents. Engineering approval remains outside the project.

**预判追问 01**　这个系统到底帮谁做什么？

**依据**　Test 041, TB/T 2074-2020. Photograph by AlexHe34, CC BY-SA 3.0. https://commons.wikimedia.org/wiki/File:Overhead-lines-railway.JPG

## 第 05 页　Two answers point to the same page

中文 1:03–1:37　|　English 0:59–1:38

指图动作　先指两个单位，再指页码和条款号。 中文留 5 秒，英文留 2 秒。

**脱稿提示**　牛米与百分数，同页不同量

**中文**

这是十一月同一道题的两次回答。左边用向量检索，找到了装配时允许的力矩偏差，单位是牛米。右边混合检索找到了第五点六点二条，测试仪精度应优于正负百分之三。两条引用都能翻到文件第十页，却只有右边回答了刚才的问题。由此可以把找到条文、引文支持和答对整题分开检查。

**English**

This is test item forty one. The answer on the left gives two values in newton metres. Both appear on the cited page. They describe allowable torque errors during assembly. The question asks about instrument accuracy. On the right, Hybrid located clause five point six point two. The instrument accuracy must be better than plus or minus three percent. Both routes point to file page ten. This mistake is why I measure retrieval, citation support and complete answers separately.

**预判追问 06**　检索命中与回答正确有什么区别？

**依据**　Frozen Flash, B2 and B3, test 041. TB/T 2074-2020, PDF p. 10, §5.6.2

## 第 06 页　How does this study build on prior work?

中文 1:37–2:01　|　English 1:38–2:00

指图动作　指右列三个研究问题，文献细节留待追问。 中文留 4 秒，英文留 4 秒。

**脱稿提示**　检索，版次，停止

**中文**

已有铁路规范问答研究让工程人员参与出题，牵引供电的综述也讨论了版本问题。本课题针对中文接触网标准，分别检查哪种检索找到的条款更多，年份有没有用对，以及证据不足时能不能及时停下来。

**English**

Railway engineers have contributed questions for a specification study. A traction power review also highlights changes of edition. My project tests how well the system locates a clause, respects the year and stops when it lacks evidence.

**预判追问 25**　铁路问答已有研究，你的贡献是什么？

**依据**　Reading guide [7], [9]–[11], [14], [16], [17]. [10] abstract only. [11] arXiv preprint

## 第 07 页　How the system works

中文 2:01–2:06　|　English 2:00–2:05

指图动作　沿下一页上下两行讲。 中文留 0 秒，英文留 0 秒。

**脱稿提示**　跟着证据走

**中文**

回到这道题，看看证据怎样从原文件进入回答。

**English**

With that distinction in mind, let us follow the evidence through the system.

**预判追问 03**　为什么选 RAG 而不微调？

**依据**　Proposal O2

## 第 08 页　Where the system can stop

中文 2:06–2:48　|　English 2:05–2:41

指图动作　沿流程从左到右，停在门控和引用校验。 中文留 7 秒，英文留 2 秒。

**脱稿提示**　先选版，再排序，生成前筛选，生成后核对

**中文**

系统采用检索增强生成。二十五份标准文档切成三千三百四十一个片段，都保留原文位置。提问后，程序先限定标准和年份。关键词检索看原词，向量检索看语义。混合检索把两路分数分别归一化，再各取一半相加。排在前五的片段还要经过证据门控，符合条件且获准发送的内容才能交给模型。最后，程序检查引文和部分量值。

**English**

I use retrieval augmented generation, or RAG. Each passage carries an edition and an original location. After filtering by edition, keyword search matches terms, dense search compares meanings and Hybrid combines their scores. A gate screens the top five passages. DeepSeek receives only permitted passages that pass. The system checks quotations and selected quantities. The reader can open the original page, paragraph or table row.

**预判追问 05**　BM25、Dense、Hybrid 有什么区别？

**依据**　ocs_qa/pipeline.py, retrieval.py, grounding.py, reader.py. Calibration w = 0.50

## 第 09 页　When to show an answer and when to pause

中文 2:48–3:23　|　English 2:41–3:19

指图动作　从 003 指到 041，比较左下两个字符。 中文留 5 秒，英文留 2 秒。

**脱稿提示**　十一月看原页判分，十二月程序查文字

**中文**

这里是十二月的两条本机回放。上面的试验定义可以带着引文展示。下面又是仪器精度题。原页是正负号，文件的文字层却把它读成了汉字“士”。模型给出了正负号，新的量值检查无法从引文确认这个符号，于是暂缓展示。这解释了为什么同一道题在十一月能得分，在新版界面却会被拦住。

**English**

These are two recorded interactions with the new model. For the definition above, the reader gets an answer with a quotation. Below, the same instrument question exposes a different problem. The extracted text represents the plus or minus sign as a Chinese character. The proposed answer has the correct sign on visual inspection. The automated check cannot establish that from the extracted text, so it withholds the answer and keeps page ten available. That caution costs us a usable answer.

**预判追问 22**　第四十一题答对了为什么还拦截？

**依据**　12 December, Pro replay 003 and 041. TB/T 2074-2020, PDF pp. 6 and 10

## 第 10 页　What the tests showed

中文 3:23–3:31　|　English 3:19–3:29

指图动作　翻到实验设计。 中文留 0 秒，英文留 0 秒。

**脱稿提示**　同题对照

**中文**

刚才的例子能解释一次错误。要比较方法，还需要让各组面对相同的问题。

**English**

These cases explain the behaviour. To measure the effect of each decision, the study compared configurations on the same questions.

**预判追问 10**　五组比较如何保持公平？

**依据**　Proposal O3–O4

## 第 11 页　What changed in each comparison?

中文 3:31–4:08　|　English 3:29–4:20

指图动作　指 20 和 80，再指 B3 与两个开关。 中文留 3 秒，英文留 0 秒。

**脱稿提示**　二十选参，八十测试，五组，评分来源

**中文**

一百道题按关联事实和对话分组，二十道用于选参数，八十道用于测试。测试里六十四道能答，十六道应该拒答或澄清。前三组只换检索方式。另两组以混合检索为基础，分别关闭年份检查和证据门控。十一月提前完成了四百次首次记录，九次引文失败保留在内。制题和评分由同一套人工智能助手流程完成，独立人工复核尚未完成。

**English**

The index holds twenty five documents and three thousand three hundred and forty one passages with vectors. Twenty development questions guided the choice of weights and thresholds. Eighty test questions remained, with related facts kept together. The study compared three retrieval methods and then switched off the edition check or the evidence gate, one at a time. Five configurations give four hundred first attempts, including nine citation failures. The same assistant workflow helped prepare and score the questions. Independent expert review is still pending. All five runs used the same generator and prompt. The edition comparison still restricts the standard family. The gate comparison still checks quotations.

**预判追问 24**　怎样证明评测不受自己出题的偏差影响？

**依据**　12 November, freeze closing-v1. PROTOCOL_ADJUSTMENT.md. 296 distinct scoring tuples for 400 first attempts

## 第 12 页　Retrieval within a specified standard

中文 4:08–4:59　|　English 4:20–4:59

指图动作　先说明范围，再指检索列和右侧整题列。 中文留 6 秒，英文留 4 秒。

**脱稿提示**　限定单份标准，六十二、四十九、六十一

**中文**

看检索结果。这里六十四道题都已经限定到一份标准，五十二道直接写明，十二道从上文继承。指定段落排进前五就算命中。关键词命中六十二题，向量四十九题，混合六十一题。混合比向量多十二题，比关键词少一题。右边看整题正确，混合是五十七题。所以在这批标准内定位的任务中，简单的关键词基线值得保留。再把两列放到一起看，五十六题既命中又答对。另有一道题虽然漏了指定段落，却从其他两页找到了足够的证据。

**English**

All sixty four answerable questions narrow the search to one document. Fifty two name the standard and twelve inherit it. BM25 found the target in the top five on sixty two questions. Dense found forty nine and Hybrid sixty one. Hybrid gained thirteen and lost one against Dense. BM25 remained competitive. On the right, Hybrid answered fifty seven questions completely. A retrieval hit by itself cannot guarantee a correct answer.

**预判追问 26**　为什么 61 次命中与 57 次答对相差四次，却有五次命中后答错？

**依据**　B1, B2, B3 first attempts. 64 answerable items from five PDFs. 52 explicit and 12 inherited scopes

## 第 13 页　What did each safeguard change?

中文 4:59–5:59　|　English 4:59–5:40

指图动作　先指左侧两种分母，转到右侧解释 050。 中文留 8 秒，英文留 4 秒。

**脱稿提示**　零错版的限制，十三到十六，筛掉二十二段仍错

**中文**

再看两个开关。左边，两组错版都是零，因为原库同系列只有一个年份，没法观察两版竞争。补充检查选了八对条款，各问两个年份。段落都带编号和年份时，打开过滤让首位选对的次数从十三次增加到十六次。这里只测了检索。右边，门控筛掉二十二段，四道题提前停止，但两组仍各有一次无依据回答。第五十题把另一种装置的要求也写了进来，那一题的五段材料都通过了门控。十二月还用同一条引文做了六个小测试。换掉数字，程序能发现。把“大于等于”改成“大于”，程序却会放行。

**English**

Both runs recorded zero wrong editions, but the index held one year per family. Clause three point eight changed from transmission efficiency to dropper fatigue. A separate test covered eight topics across two editions. Even with years in the text, three searches ranked the wrong year first. Filtering corrected all three. This measures retrieval only. The gate stopped four questions early. Without it, all four still ended in refusal. Both settings confused the same two devices.

**预判追问 27**　门控删掉 22 段，为什么无依据回答没有减少？

**依据**　B3 vs A1 and A2. Paired clause check, identifier prefix. Week 15 evidence E15-06 and E15-07

## 第 14 页　Progress and next steps

中文 5:59–6:04　|　English 5:40–5:46

指图动作　稍停，说明这是补充检查。 中文留 0 秒，英文留 0 秒。

**脱稿提示**　固定输入

**中文**

接下来把给模型的证据固定，单独看看换模型的影响。

**English**

What happens if I hold the passages fixed and change only the model that writes the answer?

**预判追问 19**　为什么用 Pro，又为什么不把原实验换成 Pro？

**依据**　December paired input lock

## 第 15 页　A paired comparison of two models

中文 6:04–6:37　|　English 5:46–6:41

指图动作　先指绿色六格，再指 1.24 秒和 2.01 秒。 中文留 4 秒，英文留 1 秒。

**脱稿提示**　同样的输入，五十加六，八道漏项

**中文**

十二月把七十份相同的输入分别交给两个模型。在六十四道可答题上，检查展示的引文是否与目标文字重合。五十题两边都重合，绿色的六题只有 Pro 重合，还有八题两边都没达到条件。Pro 的请求中位耗时也更长。这能说明引文匹配的变化，至于每个条件有没有答全，还需要逐题判分。

**English**

The original experiment used Flash. The December study replayed seventy identical inputs with Flash and Pro, making one hundred and forty requests. Ten other questions had stopped before generation. Here the measure is narrower. Does a displayed quotation overlap the target text at the correct location? Of sixty four answerable questions, both models hit fifty. Pro alone hit six. Both missed eight. Median request time rose from about one point two to two seconds. This comparison measures quotation overlap on familiar material. It cannot establish a gain in answer accuracy. Four of the six extra matches arose where the Flash answer failed a quantity check. The other two failed quotation checks.

**预判追问 21**　56/64 可以算准确率吗？

**依据**　12 December, paired_result.json. Same file and location plus eight consecutive matching non-space characters

## 第 16 页　What is complete and what still needs checking?

中文 6:37–7:13　|　English 6:41–7:13

指图动作　指澄清选项，沿下方三个节点说明进度。 中文留 5 秒，英文留 2 秒。

**脱稿提示**　已完成，已改进，待复核

**中文**

系统已经能从提问走到原文核对。比如前面提过两份标准，再问“该标准”，以前程序会自己选一本，现在会让读者先选。演示版还补了年份写法和冲突追问的检查。接下来优先请获准的读者核查二十道样题，保留分歧，再用两版条文检查完整回答。原实验和后来的改动分别记录，最后整理报告和演示。

**English**

The system now asks which standard the reader means before continuing a vague follow up. The interface is working. The November tests ran ahead of the proposal schedule. The December replay is separate. Twenty cases are ready for a second reader. The next priorities are independent checks and testing full answers across editions. The report, demo and review record are due in my plan by week twenty four.

**预判追问 18**　中期以后最值得做的一件事？

**依据**　Test 079, demo regression record, sample_design.json. Proposal milestones M3–M7

## 第 17 页　Questions

中文 7:13–7:29　|　English 7:13–7:30

指图动作　停在此页，按问题选备份页。 中文留 0 秒，英文留 0 秒。

**脱稿提示**　对象与条件

**中文**

回到开头，页码正确只是第一步。读者还需要核对原文规定了哪个对象，适用哪些条件。这也是这个系统保留原文入口的原因。谢谢各位老师，欢迎提问。

**English**

To return to my opening question, the right page is only a starting point. Readers should be able to check the object, the edition and the evidence, and see why an answer was withheld. Thank you. I welcome your questions.

**预判追问 04**　你的研究贡献是什么？

**依据**　Proposal O2. Cases 041 and 050

## 第 18 页　Reading the five targets

备份页，按评委提问使用。

**脱稿提示**　陈述和问题有不同分母

**中文**

混合组五项点估计均达到开题设定的目标。请看引文支持率，它按一百四十一条陈述计数。整题正确率按六十四道可答题计数，答漏条件也会失分。

**English**

These targets predate the run. Hybrid met all five point targets in the archived study. Citation support counts claims, while complete correctness counts questions. The incremental effect of a gate requires a separate comparison.

**预判追问 12**　引用支持率这么高，算是可靠了吗？

**依据**　Proposal §1 planning targets. B3 first attempts

## 第 19 页　How the system ranks and filters passages

备份页，按评委提问使用。

**脱稿提示**　融合看归一化，门控看原始分

**中文**

三个候选权重在开发集的召回和倒数排名上全部并列，所以按预先设定的规则取零点五。以第四十一题为例，精度段两个归一化分数是一和零点七四六，平均得到零点八七三，刚好超过装配段的零点八五九。门控另看词项覆盖率或原始余弦，两者满足一项就保留。

**English**

All three weights tied on development recall and reciprocal rank. The planned tie rule selected one half. For item forty one, the two passages scored zero point eight seven three and zero point eight five nine after fusion. The gate then checks coverage or raw cosine.

**预判追问 11**　参数怎么选，是否偷看了测试题？

**依据**　Selection evidence, B3 test 041. Rounding shown to three decimal places

## 第 20 页　Tracing all fourteen misses

备份页，按评委提问使用。

**脱稿提示**　漏项可发生在不同阶段

**中文**

只有 Pro 命中的六题中，四次是 Flash 量值不匹配，两次是引文失败。两边都漏掉的八题，三题根本没有目标段。事后修复空格后，每个模型多展示三条，但目标重合各只增加两题。

**English**

Among the six Pro only hits, Flash failed four quantity checks and two quotation checks. Of eight shared misses, three lacked the required passage and five failed quantity checks. Spacing repairs restored three displays per model, but only two additional target overlaps each. That is a post hoc replay.

**预判追问 23**　修复为什么不能算成新成绩？

**依据**　Matched generation replay and post hoc spacing audit

## 第 21 页　Scoring and sources

备份页，按评委提问使用。

**脱稿提示**　去重与遮蔽，仍有共同偏差

**中文**

四百次首次记录中的相同答案与证据组合去重后有二百九十六条，隐藏配置名称后评分，再映射回原记录。遮蔽减少了配置标签的影响，但制题和评分仍使用同一助手，不能排除共同偏差。

**English**

Four hundred first attempts map to two hundred and ninety six distinct blinded outputs. Resampling keeps related facts or dialogues together. Hiding configuration labels reduces one source of bias. Independent assessment is still needed.

**预判追问 24**　怎样证明评测不受自己出题的偏差影响？

**依据**　PROTOCOL_ADJUSTMENT.md. Scoring archive, grades.jsonl. Reading guide [1]–[17]

## 第 22 页　When does a retrieval hit lead to a correct answer?

备份页，按评委提问使用。

**脱稿提示**　五十六加五，五十六加一

**中文**

横着看，找到指定证据的六十一题里，五十六题完整正确，五题未答全或出错。竖着看，第八题没有命中指定段，但从第八页和第十四页找到了替代证据，所以一共五十七题正确。今后可在测试前标记多组充分证据。

**English**

Fifty six questions had both a hit and a complete answer. The five unsuccessful hits include incomplete answers, invalid citations and a claim about the wrong device. In case eight, retrieval missed the definition on page six. Pages eight and fourteen together supplied the answer. That exposes a limitation of having one target passage per question.

**预判追问 26**　为什么 61 次命中与 57 次答对相差四次，却有五次命中后答错？

**依据**　B3 cross-tabulation and items 008, 050. TB/T 2074-2020, PDF pp. 6, 8 and 14
