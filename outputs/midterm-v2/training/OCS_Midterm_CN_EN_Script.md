# 中期答辩中英文逐页讲稿 · 正式版

任选一种语言。按本机语音和下列指图留白，中文 7:35，英文 7:37。时长来自合成语音排练，个人语速会有差异。

打开同一份 PowerPoint，在「幻灯片放映 → 自定义幻灯片放映」选择 Full briefing。第 17 页结束主讲，随后按问题打开备份页。

时间为从开始算起的累计钟点，页码均对应主文件。

## 第 01 页　Midterm defence

中文 0:00–0:17　|　English 0:00–0:18

**中文**

各位老师好，我是黄俊凯，指导老师是黄德青教授。今天我想请各位先记住一个问题。如果一个回答写出了正确的标准号，甚至翻到了正确的页码，我们就能相信它吗？

**English**

Good morning. I am Junkai Huang, supervised by Professor Deqing Huang. Suppose an answer cites the right standard and even the right page. How much can we trust it? I will show you what happened when I tested that question.

## 第 02 页　Contents

中文 0:17–0:29　|　English 0:18–0:27

**中文**

我先展示一次真实的错误，再用系统追查原因。接着报告三组对照结果，最后讲这次换模型和改程序带来了哪些变化。

**English**

I will start with a real error, follow it through the system, present three comparisons, and finish with the changes I made after the tests.

## 第 03 页　Part 1 / The wrong quantity

中文 0:29–0:33　|　English 0:27–0:31

**中文**

先看这道题为什么会骗过读者。

**English**

Let me show you why a reader could easily miss this error.

## 第 04 页　How precise must the instrument be?

中文 0:33–1:11　|　English 0:31–1:02

指图动作　指向接触线，再看右侧提问。 中文留 4 秒，英文留 0 秒。

**中文**

照片里的支柱和上方的供电线，都是接触网的一部分。了解它的零部件时，学生常常需要在标准里查一个具体的试验要求。例如，按二〇二〇版，做紧固力矩试验时，扭矩测试仪需要多精确？这个问题看上去只差一个数字，但必须先认清问的是哪件仪器、哪种试验和哪个版本。我的系统服务于技术文档学习和查阅，实际工程审批有另外的程序。

**English**

The support structure and wires in this photograph form part of the overhead contact system. A student reading a component standard might ask how accurate the torque instrument must be for a tightening test under the twenty twenty edition. It sounds like a request for a single number. To find it, we need the correct instrument, test and edition. The intended use is studying technical documents. Engineering approval remains outside the project.

## 第 05 页　Two answers point to the same page

中文 1:11–1:51　|　English 1:02–1:41

指图动作　先指扭矩的单位，再指向右侧百分数。 中文留 5 秒，英文留 2 秒。

**中文**

这是正式测试第四十一题。左边的语义检索组给了两个数，单位是牛米。点开引用，原文确实有这两个数，可是它们管的是装配时允许的力矩偏差。右边混合检索组找到了同一页的第五点六点二条，仪器精度应优于正负百分之三。两边甚至都能把人带到文件第十页。这就说明，查到相关的一页、引用真实的一句和完整答对一个问题，要分开检验。

**English**

This is test item forty one. The answer on the left gives two values in newton metres. Both appear on the cited page. They describe allowable torque errors during assembly. The question asks about instrument accuracy. On the right, Hybrid located clause five point six point two. The instrument accuracy must be better than plus or minus three percent. Both routes point to file page ten. This mistake is why I measure retrieval, citation support and complete answers separately.

## 第 06 页　How does this study build on prior work?

中文 1:51–2:15　|　English 1:41–2:06

指图动作　从左向右对应研究依据和要检验的三个问题。 中文留 4 秒，英文留 4 秒。

**中文**

牵引供电领域的综述已经指出版本和追溯问题，铁路工程师也参与过规范问答研究。我把刚才的错例拆成三个可以测的问题。检索能找到对应条款吗？回答用对年份了吗？证据不足时系统会停吗？

**English**

Prior work on traction power highlights changing versions. Railway engineers have also worked on question answering over specifications. I use our example to test three decisions separately. Can we find the right clause, use the requested year, and stop when the evidence is too weak?

## 第 07 页　Part 2 / Following the evidence

中文 2:15–2:21　|　English 2:06–2:12

**中文**

带着这道题，看看从提问到翻回原文，中间需要做什么。

**English**

With that distinction in mind, let us follow the evidence through the system.

## 第 08 页　Where the system can stop

中文 2:21–2:57　|　English 2:12–2:48

指图动作　上排沿实线读证据流，下排看三条出口。 中文留 7 秒，英文留 2 秒。

**中文**

我采用检索增强生成，也就是 RAG。每段都带标准号、年份和原文位置。先限定版次，再用关键词找原词，用向量找相近含义，混合检索合并两者的分数。门控检查前五段，只把通过筛选且获准使用的段落交给 DeepSeek。程序再核对引文和部分量值，保留原页、段落或表格行。

**English**

I use retrieval augmented generation, or RAG. Each passage carries an edition and an original location. After filtering by edition, keyword search matches terms, dense search compares meanings and Hybrid combines their scores. A gate screens the top five passages. DeepSeek receives only permitted passages that pass. The system checks quotations and selected quantities. The reader can open the original page, paragraph or table row.

## 第 09 页　Two decisions in the working system

中文 2:57–3:37　|　English 2:48–3:26

指图动作　指上方回答，再指下方暂停提示与页码。 中文留 5 秒，英文留 2 秒。

**中文**

这里是新版在本机回放的两条真实记录。上面问试验怎么做，回答可以带着引文展示。下面又回到了仪器精度。原页上的正负号被文本层读成了汉字“士”，模型却写出了正负号。人看原页可以确认它答对了，但程序没有充分依据自己改符号，所以暂停展示，并保留打开第十页的入口。这是一次有代价的保守处理，也解释了为什么还要看原文。

**English**

These are two recorded interactions with the new model. For the definition above, the reader gets an answer with a quotation. Below, the same instrument question exposes a different problem. The extracted text represents the plus or minus sign as a Chinese character. The proposed answer has the correct sign on visual inspection. The automated check cannot establish that from the extracted text, so it withholds the answer and keeps page ten available. That caution costs us a usable answer.

## 第 10 页　Part 3 / Controlled comparisons

中文 3:37–3:46　|　English 3:26–3:35

**中文**

这两条记录能解释系统怎样工作。要判断哪个环节有效，还要让不同方案回答同一批问题。

**English**

These cases explain the behaviour. To measure the effect of each decision, I compared configurations on the same questions.

## 第 11 页　Three questions and five configurations

中文 3:46–4:29　|　English 3:35–4:27

指图动作　先说分组，再点明每组的变量。 中文留 3 秒，英文留 0 秒。

**中文**

语料库有二十五份文档、三千三百四十一个文本块和对应向量。一百道题中，二十道开发题用于选权重和门槛，其余八十道用于测试，相关事实和对话放在同一侧。第一问比较关键词、向量和混合检索。后两问以混合组为基准，分别关掉年份检查和证据门控。五组共四百次首次记录，九次引文失败留在原位。制题和评分使用了同一套助手辅助的原文核查流程，独立专家复核仍待完成。

**English**

The index holds twenty five documents and three thousand three hundred and forty one passages with vectors. Twenty development questions selected weights and thresholds. Eighty test questions remained, with related facts kept together. I compared three retrieval methods. I then switched off the edition check or the evidence gate, one at a time. Five configurations give four hundred first attempts, including nine citation failures. The same assistant workflow helped prepare and score the questions. Independent expert review is still pending. All five runs used the same generator and prompt. The edition comparison still restricts the standard family. The gate comparison still checks quotations.

## 第 12 页　Hybrid found more evidence than Dense

中文 4:29–5:08　|　English 4:27–5:07

指图动作　先看顶端的命中和正确，再指向下面的成对差值。 中文留 6 秒，英文留 4 秒。

**中文**

看左边，指定证据排进前五就算命中。六十四题里，关键词命中六十二题，向量四十九，混合六十一。逐题看，混合比向量多找到十三题，也丢了一题。对关键词，混合只少一道，差值区间包含零。右边看完整回答。混合答对五十七题，其中一题靠另外两页也答对了。这就是为什么命中和正确要分开算。

**English**

A hit means that a target appeared in the first five passages. On sixty four questions, BM25 found sixty two targets, Dense forty nine and Hybrid sixty one. Against Dense, Hybrid gained thirteen and lost one. Against BM25, it lost one and the interval includes zero. The right column counts complete answers. Hybrid answered fifty seven correctly. One used two other pages to answer correctly even though retrieval missed the designated passage.

## 第 13 页　What did each safeguard change?

中文 5:08–5:51　|　English 5:07–5:46

指图动作　两个分母要分别说，指出八张书目卡的局限。 中文留 8 秒，英文留 4 秒。

**中文**

第二问，六十八个明确版本请求，两组都没有错版。每个系列只收了一版，所以缺少不同版本竞争。另做的八道书目题，过滤让首位命中从两题变成八题，仅验证选书。第三问，门控移除了二十二段，让四个问题提前停止。关掉门控，这四题在生成后也拒答了。两组都在同一道题混用了两个装置的要求，所以未观察到无依据回答减少。

**English**

Both settings had zero wrong editions in sixty eight requests. Each family offered just one year. In a separate check of document identity, filtering raised first place matches from two to eight out of eight. We still need competing clauses. The gate removed twenty two passages. Four questions stopped early, but without the gate all four still ended in refusal. Both settings made the same unsupported claim about a different device. The gate changed the path without improving that outcome.

## 第 14 页　Part 4 / What changed at midterm

中文 5:51–5:58　|　English 5:46–5:52

**中文**

如果把检索结果完全固定，只换负责组织文字的模型，又会发生什么？

**English**

What happens if I hold the passages fixed and change only the model that writes the answer?

## 第 15 页　A paired comparison of two models

中文 5:58–6:43　|　English 5:52–6:48

指图动作　先读深蓝和绿色，再看没命中的灰色。 中文留 4 秒，英文留 1 秒。

**中文**

原实验用的是 Flash。十二月我固定混合组的七十份生成输入，分别调用 Flash 和 Pro，共一百四十次。另外十题在生成前就停了。这里换一个更窄的指标，只看展示的引文有没有对上目标位置和原句。六十四道可答题里，两个模型共同命中五十道，只有 Pro 命中六道，两个都没命中八道。Pro 的请求中位耗时从约一点二秒增加到两秒。这是同一批已知材料上的引文检查，不能把它说成正确率提升了九个百分点。

**English**

The original experiment used Flash. In December I replayed seventy identical inputs with Flash and Pro, making one hundred and forty requests. Ten other questions had stopped before generation. Here the measure is narrower. Does a displayed quotation overlap the target text at the correct location? Of sixty four answerable questions, both models hit fifty. Pro alone hit six. Both missed eight. Median request time rose from about one point two to two seconds. This comparison measures quotation overlap on familiar material. It cannot establish a gain in answer accuracy. Four of the six extra matches arose where the Flash answer failed a quantity check. The other two failed quotation checks.

## 第 16 页　What is complete and what still needs checking?

中文 6:43–7:19　|　English 6:48–7:20

指图动作　先指澄清选项，再沿时间顺序讲已完成和待验证的任务。 中文留 5 秒，英文留 2 秒。

**中文**

举个修复的例子。上文提到两份标准，又问该标准，程序现在会请读者先选择。对照开题计划，系统集成已完成，十一月提前完成了冻结和四百次首次实验。十二月的新模型检查单列。下一步请评阅人核对已抽出的二十道题，优先寻找内容变化的正式版本。到第二十四周，完成报告、演示和分歧记录。

**English**

The system now asks which standard the reader means before continuing a vague follow up. The interface is working. The November tests ran ahead of the proposal schedule. I keep the December replay separate. I have prepared twenty cases for a second reader. The next priorities are independent checks and genuine changes between editions. The report, demo and review record are due in my plan by week twenty four.

## 第 17 页　Questions

中文 7:19–7:35　|　English 7:20–7:37

**中文**

回到开头，页码正确只是第一步。这个项目的价值，是让读者看清答案对应的对象、版本和依据，也能看见系统为什么停下来。谢谢各位老师，欢迎提问。

**English**

To return to my opening question, the right page is only a starting point. Readers should be able to check the object, the edition and the evidence, and see why an answer was withheld. Thank you. I welcome your questions.

## 第 18 页　Reading the five targets

备份页，按评委提问使用。

**中文**

这五个目标在开题时就已确定。混合组的五项点估计均达到预设值，但引文支持按陈述计算，完整正确按问题计算。比较门控的效果需要看开关差值。

**English**

These targets predate the run. Hybrid met all five point targets in the archived study. Citation support counts claims, while complete correctness counts questions. The incremental effect of a gate requires a separate comparison.

## 第 19 页　Retrieval and ablation rules

备份页，按评委提问使用。

**中文**

权重只用开发题选，先看召回再看倒数排名，仍并列优先零点五。版本消融仍保留标准系列，门控消融仍保留提示词、引用校验和异常处理。门控只需词项覆盖或原始余弦有一个过线。

**English**

Development recall selected the weight, then reciprocal rank, then a preference for one half. The edition ablation keeps the family. The gate ablation keeps the prompt, citation checks and error handling. Either threshold can admit a passage.

## 第 20 页　Tracing all fourteen misses

备份页，按评委提问使用。

**中文**

只有 Pro 命中的六道中，Flash 有四次量值检查没过，两次引文检查没过。共同漏掉的八道中，三道在检索阶段就缺少目标段，五道被量值检查拦住。后来修复空格，两边各有三条重新通过展示，但引文重合各只多两题。这是事后分析。

**English**

Among the six Pro only hits, Flash failed four quantity checks and two quotation checks. Of eight shared misses, three lacked the required passage and five failed quantity checks. Spacing repairs restored three displays per model, but only two additional target overlaps each. That is a post hoc replay.

## 第 21 页　Scoring and sources

备份页，按评委提问使用。

**中文**

四百个首次槽位对应二百九十六个去重遮蔽输出，评分再映射回所有槽位。抽样时按同一事实或对话组一起抽。遮蔽配置可以减少标签影响，仍然需要独立评分验证。

**English**

Four hundred first attempts map to two hundred and ninety six distinct blinded outputs. Resampling keeps related facts or dialogues together. Hiding configuration labels reduces one source of bias. Independent assessment is still needed.

## 第 22 页　When does a retrieval hit lead to a correct answer?

备份页，按评委提问使用。

**中文**

混合组的六十一道命中和五十七道正确，重合五十六道。五道命中却答错，原因包括遗漏条件、引文校验失败和对象混淆。第八题恰好相反，没找到第六页定义，但第八页交代安装条件，第十四页说明测动态效率，所以整题答对。今后应在评测之前标记多组等价证据。

**English**

Fifty six questions had both a hit and a complete answer. The five unsuccessful hits include incomplete answers, invalid citations and a claim about the wrong device. In case eight, retrieval missed the definition on page six. Pages eight and fourteen together supplied the answer. That exposes a limitation of having one target passage per question.
