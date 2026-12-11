# 中期答辩中英文逐页讲稿 · 五分钟版

任选一种语言。按本机语音和下列指图留白，中文 4:51，英文 4:49。时长来自合成语音排练，个人语速会有差异。

打开同一份 PowerPoint，在「幻灯片放映 → 自定义幻灯片放映」选择 Five-minute route。这个顺序会从第 6 页直接跳到第 8 页。

时间为从开始算起的累计钟点，页码均对应主文件。

## 第 01 页　Midterm defence

中文 0:00–0:12　|　English 0:00–0:13

**中文**

各位老师好，我是黄俊凯，导师是黄德青教授。我用一道答错过的题，说明这个接触网标准问答项目为什么值得做。

**English**

Good morning. I am Junkai Huang, supervised by Professor Deqing Huang. One real mistake will help explain why a standards assistant needs to show its evidence.

## 第 02 页　Contents

中文 0:12–0:17　|　English 0:13–0:18

**中文**

我按问题、系统、实测和改进四部分汇报。

**English**

I will cover the problem, the system, the evidence and the revisions.

## 第 03 页　Part 01 • The reading problem

中文 0:17–0:19　|　English 0:18–0:21

**中文**

先看真实的查阅问题。

**English**

First, the reading problem.

## 第 04 页　What exactly is the reader asking for?

中文 0:19–0:49　|　English 0:21–0:51

指图动作　指向接触网照片，再看右侧问题。 中文留 4 秒，英文留 2 秒。

**中文**

照片里是接触网。我研究的是它的标准文件。读者搜“扭矩”，会同时看到仪器精度和装配公差。一次有用的查询要把对象、版次和出处三个信息对在一起。比如，要求写给部件还是写给检测仪器，单位是百分数还是力矩单位，答案会完全不同。

**English**

This is the overhead contact system. I study its documents. A search for torque can return both instrument precision and assembly tolerance. A useful answer has to match the object, the requested edition and a traceable source. A percentage describes one kind of requirement. A torque unit describes another. That distinction matters before any number can be used.

## 第 05 页　A citation can support the wrong answer

中文 0:49–1:22　|　English 0:51–1:23

指图动作　先指左侧 N·m，再指右侧百分号。 中文留 6 秒，英文留 4 秒。

**中文**

第 41 题问仪器精度。Dense 答的是装配公差，引用是真的，对象却错了。Hybrid 这次答到仪器，并能回到 PDF 第 10 页 5.6.2 条。这就是为什么“有出处”和“整题答对”要分别评分。这里先请看两个单位，再看右边的原页位置。评委也可以用同样的方法核查回答。

**English**

Test question forty-one asks how precise the instrument must be. Dense cited a real passage about assembly torque tolerance. Hybrid found the instrument requirement on PDF page ten. The citation and the answer have to pass two different checks. Look at the two units, then at the file-page reference. A reader can repeat this check without trusting the wording of either answer.

## 第 06 页　Part 02 • From question to page

中文 1:22–1:24　|　English 1:23–1:26

**中文**

再看系统怎么查。

**English**

Next, how does the system work?

## 第 08 页　The reader can open the cited page

中文 1:24–2:03　|　English 1:26–2:02

指图动作　指出界面里的来源 1 和下方 PDF 页码。 中文留 6 秒，英文留 4 秒。

**中文**

看实际界面就能理解 RAG。系统先在获准使用的文件里找证据，按年份筛选，让 DeepSeek 根据候选片段作答，再核对引文。这里是实测屏幕，可以从答案点回 PDF。缺版本就说明缺哪一版，证据不足时可以拒答。演示时可以先展开“来源1”，再点“查看 PDF 原文页”。光有页面链接还不够，仍要看这一行是否真的在说仪器。

**English**

The live interface shows what retrieval-augmented generation means here. The system selects the edition, retrieves evidence, asks DeepSeek to draft an answer, and checks the citations. In the recorded session I could open the original PDF from the answer. An absent edition and insufficient evidence have separate responses. I can expand source one and open its page. The final check is to read the sentence and see whether the instrument is its subject.

## 第 09 页　Part 03 • What the experiments show

中文 2:03–2:06　|　English 2:02–2:05

**中文**

下面看每一步的实际贡献。

**English**

What did each component contribute?

## 第 10 页　One benchmark tests three questions

中文 2:06–2:38　|　English 2:05–2:39

指图动作　指 20／80 划分，再指 80 × 5。 中文留 3 秒，英文留 3 秒。

**中文**

20 道开发题选参数，冻结后用同一批 80 道测试题跑五组，得到 400 个首次记录。三组比较检索，两组在 Hybrid 上分别关闭年份检查或门控。64 道可答题看能否找到并答对，16 道另外检查拒答和澄清。调参只看开发题；测试开始后，提问、提示词和模型设置都固定。

**English**

Twenty development questions selected the settings. Eighty held-out questions then ran in five configurations, giving four hundred first attempts. Three compare retrieval methods. Two turn off either the edition check or the gate. The sixty-four answerable and sixteen unanswerable items have different scoring denominators. The settings were chosen before testing. The same questions and prompts went to every configuration.

## 第 11 页　BM25 led on the frozen questions

中文 2:38–3:09　|　English 2:39–3:09

指图动作　依次指三根条，最后指单列的 9/12。 中文留 4 秒，英文留 3 秒。

**中文**

BM25 找到 62/64，Dense 为 49/64，Hybrid 为 61/64。当前语料我选 BM25 作为默认。额外四份资料的 12 道新题只有 9 道命中，所以这个建议有范围。检索到出处以后，仍要检查答案问对了对象。这三个数的分母都是 64，可直接比较。

**English**

BM25 found sixty-two of sixty-four targets, Dense forty-nine, and Hybrid sixty-one. BM25 is the best-supported default for this collection. On twelve new targets in four other documents it found nine. That follow-up check helps show where the recommendation may stop holding. The shared denominator is sixty-four, so the three bars can be compared directly.

## 第 12 页　Edition and evidence checks have different limits

中文 3:09–3:48　|　English 3:09–3:47

指图动作　先指两组同分的分母，再指下方的两项诊断。 中文留 6 秒，英文留 4 秒。

**中文**

冻结库缺双版本，两组都为 0/68 错版。补充测试核对了两对真实标准，用 8 个书目问题看检索，首位正确分别为 8 次和 2 次。门控将 370 段筛到 348 段，但开关两组都出现了 1/80 的无支持回答。它能筛材料，语义是否支撑仍要另评。正式实验出的答案与补充测试返回的书目卡，用各自的分母报告。

**English**

Both settings gave zero wrong-edition answers in the original single-edition corpus. A separate test used two real edition pairs. Correct first-ranked cards were eight of eight with filtering and two without. The gate reduced 370 passages to 348, yet both settings produced one unsupported answer in eighty. Screening evidence and judging its meaning are separate steps. The first study counts answers. The supplementary study counts source cards.

## 第 13 页　Part 04 • Progress and next checks

中文 3:48–3:50　|　English 3:47–3:50

**中文**

最后看一次实际改进。

**English**

One failure led to a change.

## 第 14 页　An ambiguous follow-up now asks for a choice

中文 3:50–4:15　|　English 3:50–4:15

指图动作　指向界面要求选择标准的原话。 中文留 5 秒，英文留 3 秒。

**中文**

上文有两份标准，再问“该标准的最小长度”，旧系统会选一本列数值。现在它先让用户选，指定标准后再接着原问题查。这是由真实失败驱动的修复。修复做了回归，原来的失败仍在原实验里。

**English**

After two standards had been mentioned, the old system answered an ambiguous minimum-length question using one of them. The new system asks the reader to choose, then carries the pending question forward. We tested both a single choice and an explicit comparison. The old failure remains in the original study.

## 第 15 页　What remains before the final defence

中文 4:15–4:44　|　English 4:15–4:43

指图动作　指出 W24 以及下方第一项独立复核。 中文留 4 秒，英文留 2 秒。

**中文**

正式实验和修复都有证据。下一阶段优先做独立原页复核，把两组版本的验证扩展到更多条款，并检查 Word 分段和 PDF 文字误识。正式可答题只来自五份 PDF，因此需要保留覆盖范围和评分方法的限制。这些是中期之后能够逐条验收的任务。

**English**

The primary study and the follow-up fix both have records. Next I would seek independent source review, extend edition checks to substantive clauses and investigate paragraph splitting and noisy PDF text. The answerable test items came from only five PDFs, so the limits of coverage matter. Each remaining task has evidence we can check at the next review.

## 第 16 页　Questions

中文 4:44–4:51　|　English 4:43–4:49

**中文**

希望读者能查回原文，也能看懂系统为什么答错。谢谢各位老师。

**English**

Readers can check the source, and we can investigate failures. Thank you.
