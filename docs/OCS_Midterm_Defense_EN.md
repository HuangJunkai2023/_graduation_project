# 中期答辩逐页双语讲稿

主讲 8 页，排练目标 4 分 35 秒。第 9–13 页仅在问答时使用。

## Slide 1 — Cover（13 秒）

Good morning. I’m Junkai Huang. I’ll show how my system answers questions about overhead contact system standards and how I tested it.

各位老师早上好，我是黄俊凯。今天我会展示系统如何回答接触网标准问题，以及我如何测试它。

**讲述提示**　目视评委，直接进入工作进展，不读完整题目。

## Slide 2 — Project Progress（33 秒）

I indexed twenty-five standards from fifteen files. Each of the 3,341 passages has a vector for semantic search. The benchmark contains a hundred questions. I completed four hundred test runs across five configurations. In December, the system passed 249 software tests and twenty-one browser checks. Manual verification is the next step.

我从十五个文件中整理出二十五份标准，为三千三百四十一段文本分别建立了向量。基准共一百道题，已完成五种配置下的四百次测试，12 月 26 日复测通过 249 项软件测试和 21 项浏览器检查。下一步是人工核验。

**讲述提示**　先指 25 和 3,341，再指 400。软件测试和浏览器检查验证功能，不能当作准确率。

## Slide 3 — System Implementation（34 秒）

Here, a reader asks how to apply torque and what to inspect. The system checks the edition, then combines keyword and semantic search. If no passage passes the Evidence Gate, it stops. Otherwise, DeepSeek drafts an answer. In this saved example, the reader can open page six and check the test procedure against the original standard.

读者想知道如何施加紧固力矩、需要检查什么。系统先核对版本，再结合关键词与语义检索。如果没有段落通过证据门控，就停止生成。否则由 DeepSeek 起草回答。在这个存档案例中，读者可以打开第六页，直接对照标准原文检查试验步骤。

**讲述提示**　按编号指向问题、回答和出处。截图是 12 月 V4 Pro 回放。系统用于学习和查阅，不用于工程认证。

## Slide 4 — Experimental Design（41 秒）

Related questions stayed in the same set. Twenty questions guided parameter selection. I tested five configurations on the remaining eighty using DeepSeek Flash. Three compare retrieval methods. Two disable either the year check or the gate. All first attempts count, including nine citation failures. The same AI assistant drafted questions and assigned preliminary grades with configuration names hidden. That still leaves a risk of bias.

相关问题保留在同一集合中。二十道题用于选参，其余八十题用 DeepSeek Flash 在五个配置下测试。前三组比较检索方法，后两组分别关闭年份检查或证据门控。九次引用失败也保留在首次结果中。同一 AI 助手参与制题和初评，尽管隐藏了配置名称，仍可能存在同源偏差。

**讲述提示**　指向 B3 和两组消融。A1 保留标准系列，A2 保留提示词、引用校验和错误处理。九次重试另存。

## Slide 5 — Retrieval Performance（47 秒）

For each answerable question, I checked whether the reference passage appeared in the top five. BM25 found it in sixty-two cases, Hybrid in sixty-one and Dense in forty-nine. Exact technical terms may help explain why BM25 performed well here. Why did Dense miss question forty-one? It found a tolerance in newton metres. The question asked about instrument accuracy, measured as a percentage. Hybrid found that requirement on the very same page. Here, the unit helps us spot the difference.

对每道可回答题，我检查指定证据是否进入前五。BM25 命中六十二题，Hybrid 六十一题，Dense 四十九题。精确的技术术语可能有利于 BM25。第 041 题中，Dense 找到了单位为牛米的装配扭矩允许偏差。问题问的是仪器精度，单位为百分数。Hybrid 在同一页找到了这项要求。看单位就能识别两者的差别。

**讲述提示**　指蓝色柱和两个单位。比较按原始计数计算。当前样本中 BM25 仅多命中一题，不能断言普遍更好。

## Slide 6 — Standard Edition Verification（35 秒）

Clause three point eight describes transmission efficiency in one edition and dropper fatigue in another. Neither configuration gave a wrong-edition answer in the main test. But each family had only one edition available. I then tested paired excerpts from two editions. Filtering improved first-place matches from thirteen to sixteen out of sixteen. This measures clause selection only.

一版的第 3.8 条讲传动效率，另一版讲吊弦疲劳。主实验两组均无错版回答，但每个系列只有一个可用版本。因此我用两个版本的条款节选做了补充测试。十六次检索中，首位命中从十三次提高到十六次。这只验证了条款定位。

**讲述提示**　先看左侧两个 3.8，再看右侧 0/68 与 13/16、16/16。补充实验使用 BM25，节选带编号和年份。

## Slide 7 — Evidence Verification and Error Analysis（40 秒）

For unanswerable questions, the gate removed twenty-two of fifty passages and saved four model calls. Each setting still produced one unsupported answer. In question fifty, all five passages passed, but the answer applied a requirement to the wrong device. A separate check caught another problem. Text extraction changed a plus-or-minus sign into a Chinese character. The system withheld the answer and directed the reader to the original page.

在不可回答题中，在不可回答题中，门控剔除了五十个候选段次中的二十二个，少调用模型四次。两组仍各有一次无依据回答。第 050 题的五段证据都通过门控，回答却把要求用在错误的设备上。另一项独立检查发现，文本提取把正负号变成了汉字“士”。系统暂缓展示回答，提示读者核对原页。

**讲述提示**　左侧讲 050 的语义错误，右侧回到 041 的符号问题。量值核验是后续改进，不能计作门控成效。

## Slide 8 — Conclusions and Next Steps（32 秒）

BM25 had the highest recall here. Filtering helped locate clauses, and the gate saved calls. I plan to verify all hundred questions against the sources and manually rescore 296 distinct records. I’ll report where my judgements differ from the initial grades. Thank you. I welcome your questions.

本次 BM25 召回率最高，版本过滤有助于定位条款，门控减少了调用。下一步我计划逐题核对一百道题的原文依据，人工重评二百九十六条不同的记录，并报告与初评分歧对结论的影响。谢谢各位老师，欢迎提问。

**讲述提示**　在此停留。若问评分，跳到第 12 页。本人看过原结果，事后复核仍有偏差，不能称为独立评阅。

## 备用第 9 页　System Architecture

离线阶段使用 Python 解析、分块并建索引，在线阶段由 Streamlit 展示回答及来源。 注意量值验证是后续改进，主实验使用冻结的 Flash 版本。

## 备用第 10 页　Hybrid Retrieval

开发集两项指标上三个权重均并列，按预设规则选 0.50，未用测试集选参。另用 12 个事实各问四次，仅看检索。在不指定编号的 12 个口语问法中，BM25、Dense、Hybrid 各命中 2、8、9 次。与 64 道主测试题分别报告，不能推及所有用户。

## 备用第 11 页　Evidence Gate

第 006、069 题在原始两组运行中的排名不同。固定列表重放只检验候选筛选。另用 4 对固定证据案例，门控放行全部 8 个。在设计为证据不足的 4 个案例中，模型拒答 2 个，当前展示检查拦住另 2 个。G4 的质量与长度混淆是在观察错误后才修复的，不能回填成原来的成绩。

## 备用第 12 页　Detailed Experimental Results

五组各 80 条首次记录，全部保留。只有题号、题目快照、回答、主张、证据内容和顺序、返回状态相同才共享评分。240 条各对应一次，56 条对应 160 次，共 296 条。配置名已隐藏，同一 AI 制题和初评的偏差仍在。本人计划逐题核对 100 题并人工重评 296 条。本人已看过原结果，将按单人事后复核报告分歧和影响，暂无独立评分人。配对分组 bootstrap 使用 50 个测试组、2,000 次重采样，随机种子 3801。Hybrid 对 Dense 的 Recall@5 差值为 +18.75 个百分点，95% 区间 [+6.90, +32.00]。对 BM25 为 −1.56 个百分点，95% 区间 [−4.35, 0.00]。引用支持与回答正确性是不同指标。

## 备用第 13 页　Additional Model Comparison

后续固定输入重放独立于原 400 次实验。每个模型 70 条输入，其中 64 道可回答题用于引文匹配。
