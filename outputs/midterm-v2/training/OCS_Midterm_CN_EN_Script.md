# 中期答辩中英文逐页讲稿 · 正式版

任选一种语言。按本机语音和下列指图留白，中文 7:37，英文 7:39。时长来自合成语音排练，个人语速会有差异。

打开同一份 PowerPoint，在「幻灯片放映 → 自定义幻灯片放映」选择 Full briefing。第 16 页结束主讲，随后按问题打开备份页。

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

## 第 06 页　Part 2 / Following the evidence

中文 1:51–1:57　|　English 1:41–1:47

**中文**

带着这道题，看看从提问到翻回原文，中间需要做什么。

**English**

With that distinction in mind, let us follow the evidence through the system.

## 第 07 页　Where the system can stop

中文 1:57–2:46　|　English 1:47–2:35

指图动作　上排沿实线读证据流，下排看三条出口。 中文留 5 秒，英文留 0 秒。

**中文**

我采用检索增强生成，也就是 RAG。先把许可使用的文件切成短段，每段都带标准编号、年份和原始位置。提问时先限定版本，再让关键词检索找原词，或让向量检索找相近含义，也可以合并两个排名信号。取前五段后，证据门控筛掉线索过弱的段落。只有剩下的获准片段才会交给 DeepSeek 组织答案。程序再逐句核对引文和常见量值，读者仍然可以打开原件。如果文档是 Word，显示段落或表格行，方便读者自己找到原句。

**English**

I use retrieval augmented generation, or RAG. Each passage carries a standard number, edition and original location. A question first limits the eligible documents. Keyword search matches exact terms. Dense search compares meanings through vectors. Hybrid combines their scores. An evidence gate screens the first five passages. DeepSeek receives the permitted passages that survive. The program checks each quotation and selected quantities. The reader can still inspect the original file. A PDF page stays attached to its passage. For a Word document, the system records a paragraph or a table row instead.

## 第 08 页　Two decisions in the working system

中文 2:46–3:25　|　English 2:35–3:13

指图动作　指上方回答，再指下方暂停提示与页码。 中文留 5 秒，英文留 2 秒。

**中文**

这里是新版在本机回放的两条真实记录。上面问试验怎么做，回答可以带着引文展示。下面又回到了仪器精度。原页上的正负号被文本层读成了汉字“士”，模型却写出了正负号。人看原页可以确认它答对了，但程序没有充分依据自己改符号，所以暂停展示，并保留打开第十页的入口。这是一次有代价的保守处理，也解释了为什么还要看原文。

**English**

These are two recorded interactions with the new model. For the definition above, the reader gets an answer with a quotation. Below, the same instrument question exposes a different problem. The extracted text represents the plus or minus sign as a Chinese character. The proposed answer has the correct sign on visual inspection. The automated check cannot establish that from the extracted text, so it withholds the answer and keeps page ten available. That caution costs us a usable answer.

## 第 09 页　Part 3 / Controlled comparisons

中文 3:25–3:35　|　English 3:13–3:22

**中文**

这两条记录能解释系统怎样工作。要判断哪个环节有效，还要让不同方案回答同一批问题。

**English**

These cases explain the behaviour. To measure the effect of each decision, I compared configurations on the same questions.

## 第 10 页　Three questions and five configurations

中文 3:35–4:17　|　English 3:22–4:14

指图动作　先说分组，再点明每组的变量。 中文留 3 秒，英文留 0 秒。

**中文**

语料库有二十五份文档、三千三百四十一个文本块和对应向量。一百道题中，二十道开发题用于选权重和门槛，其余八十道用于测试，相关事实和对话放在同一侧。第一问比较关键词、向量和混合检索。后两问以混合组为基准，分别关掉年份检查和证据门控。五组共四百次首次记录，九次引文失败留在原位。制题和评分使用了同一套助手辅助的原文核查流程，独立专家复核仍待完成。

**English**

The index holds twenty five documents and three thousand three hundred and forty one passages with vectors. Twenty development questions selected weights and thresholds. Eighty test questions remained, with related facts kept together. I compared three retrieval methods. I then switched off the edition check or the evidence gate, one at a time. Five configurations give four hundred first attempts, including nine citation failures. The same assistant workflow helped prepare and score the questions. Independent expert review is still pending. All five runs used the same generator and prompt. The edition comparison still restricts the standard family. The gate comparison still checks quotations.

## 第 11 页　Hybrid found more evidence than Dense

中文 4:17–5:01　|　English 4:14–5:05

指图动作　先比证据列，再看整题正确列。 中文留 4 秒，英文留 2 秒。

**中文**

先看左列，在六十四道可回答题中，正确依据出现在前五段就算命中。关键词检索命中六十二题，向量检索四十九题，混合检索六十一题。混合比向量多十二题，却比关键词少一题。再看右列，混合组完整答对五十七题。题里常出现标准号和专业原词，可能有利于关键词匹配。换到额外四份资料上检查，关键词检索只命中了十二个指定位置中的九个，所以结论要限定在现有题集。

**English**

On the left, a hit means the required evidence appeared in the first five passages. Out of sixty four answerable items, keyword search found sixty two, Dense found forty nine and Hybrid found sixty one. Hybrid gained twelve over Dense and trailed keyword search by one. The right column counts complete answers. Hybrid produced fifty seven. Many questions contain exact technical terms, which may favour keyword search. On four additional documents it found only nine of twelve specified passages. When I resampled related questions together, the interval for Hybrid against Dense stayed above zero. The interval against keyword search included zero.

## 第 12 页　What did each safeguard change?

中文 5:01–5:48　|　English 5:05–5:46

指图动作　两个分母要分别说，指出八张书目卡的局限。 中文留 6 秒，英文留 2 秒。

**中文**

第二问是版本。开启和关闭年份检查，六十八道明确指定版次的题都没有错版。可库里每个系列只收了一版，很难让两个年份真正竞争。另用两组新旧版做了八道书目卡检索，开关前后第一名命中从二次变成八次，范围仅限书目定位。第三问是门控。它从三百七十段中筛走二十二段，但开关两组各有一次无支持回答，都是十六道不可答题中合理拒答十四道。因此，我还不能说门控改善了最终回答。

**English**

For editions, both settings recorded zero wrong editions in sixty eight requests. The frozen collection had only one admitted year per family. A separate eight question exercise put two years in competition. Filtering raised first place matches from two to eight, but these were bibliographic cards. For the gate, twenty two passages were removed. Each setting still produced one unsupported answer and fourteen appropriate refusals out of sixteen. The filtering changed the inputs. We saw no gain on those answer measures.

## 第 13 页　Part 4 / What changed at midterm

中文 5:48–5:55　|　English 5:46–5:52

**中文**

如果把检索结果完全固定，只换负责组织文字的模型，又会发生什么？

**English**

What happens if I hold the passages fixed and change only the model that writes the answer?

## 第 14 页　A paired comparison of two models

中文 5:55–6:40　|　English 5:52–6:47

指图动作　先读深蓝和绿色，再看没命中的灰色。 中文留 4 秒，英文留 1 秒。

**中文**

原实验用的是 Flash。十二月我固定混合组的七十份生成输入，分别调用 Flash 和 Pro，共一百四十次。另外十题在生成前就停了。这里换一个更窄的指标，只看展示的引文有没有对上目标位置和原句。六十四道可答题里，两个模型共同命中五十道，只有 Pro 命中六道，两个都没命中八道。Pro 的请求中位耗时从约一点二秒增加到两秒。这是同一批已知材料上的引文检查，不能把它说成正确率提升了九个百分点。

**English**

The original experiment used Flash. In December I replayed seventy identical inputs with Flash and Pro, making one hundred and forty requests. Ten other questions had stopped before generation. Here the measure is narrower. Does a displayed quotation overlap the target text at the correct location? Of sixty four answerable questions, both models hit fifty. Pro alone hit six. Both missed eight. Median request time rose from about one point two to two seconds. This comparison measures quotation overlap on familiar material. It cannot establish a gain in answer accuracy. Four of the six extra matches arose where the Flash answer failed a quantity check. The other two failed quotation checks.

## 第 15 页　What the errors changed

中文 6:40–7:21　|　English 6:47–7:22

指图动作　指向澄清按钮和下方待验证项。 中文留 3 秒，英文留 0 秒。

**中文**

错误还改变了界面。比如前面提到两份标准，再问“该标准的最小长度”，旧系统选了一份就作答。现在先让用户选，保留原问题重新查，依据仍然不足就停。程序还修复了部分小数和单位中多出的空格，修复后的回放单列报告。接下来最重要的两件事，一是用真实新旧版中内容不同的条文检验错版，二是让独立评阅人回看原页和答案，记录分歧，再完成正式报告和演示。

**English**

An earlier system picked one of two standards when the reader said that standard. The revised interface asks the reader to choose, resumes the question, and can still withhold an answer. I also corrected spacing in split decimal values and units. I report that replay separately. Next, I need passages that differ across genuine editions and an independent reviewer to check the answers against the original pages. These checks take priority before the final report and demonstration.

## 第 16 页　Questions

中文 7:21–7:37　|　English 7:22–7:39

**中文**

回到开头，页码正确只是第一步。这个项目的价值，是让读者看清答案对应的对象、版本和依据，也能看见系统为什么停下来。谢谢各位老师，欢迎提问。

**English**

To return to my opening question, the right page is only a starting point. Readers should be able to check the object, the edition and the evidence, and see why an answer was withheld. Thank you. I welcome your questions.

## 第 17 页　Reading the five targets

备份页，按评委提问使用。

**中文**

这五个目标在开题时就已确定。混合组的五项点估计均达到预设值，但引文支持按陈述计算，完整正确按问题计算。比较门控的效果需要看开关差值。

**English**

These targets predate the run. Hybrid met all five point targets in the archived study. Citation support counts claims, while complete correctness counts questions. The incremental effect of a gate requires a separate comparison.

## 第 18 页　Retrieval and ablation rules

备份页，按评委提问使用。

**中文**

权重只用开发题选，先看召回再看倒数排名，仍并列优先零点五。版本消融仍保留标准系列，门控消融仍保留提示词、引用校验和异常处理。门控只需词项覆盖或原始余弦有一个过线。

**English**

Development recall selected the weight, then reciprocal rank, then a preference for one half. The edition ablation keeps the family. The gate ablation keeps the prompt, citation checks and error handling. Either threshold can admit a passage.

## 第 19 页　Tracing all fourteen misses

备份页，按评委提问使用。

**中文**

只有 Pro 命中的六道中，Flash 有四次量值检查没过，两次引文检查没过。共同漏掉的八道中，三道在检索阶段就缺少目标段，五道被量值检查拦住。后来修复空格，两边各有三条重新通过展示，但引文重合各只多两题。这是事后分析。

**English**

Among the six Pro only hits, Flash failed four quantity checks and two quotation checks. Of eight shared misses, three lacked the required passage and five failed quantity checks. Spacing repairs restored three displays per model, but only two additional target overlaps each. That is a post hoc replay.

## 第 20 页　Scoring and sources

备份页，按评委提问使用。

**中文**

四百个首次槽位对应二百九十六个去重遮蔽输出，评分再映射回所有槽位。抽样时按同一事实或对话组一起抽。遮蔽配置可以减少标签影响，仍然需要独立评分验证。

**English**

Four hundred first attempts map to two hundred and ninety six distinct blinded outputs. Resampling keeps related facts or dialogues together. Hiding configuration labels reduces one source of bias. Independent assessment is still needed.
