# 交大中期答辩问答与追问

每题先用粗体问题下面的一两句话作答。评委继续追问时，再给分母、案例或限制。括号页码对应正式 PPT。

### 01　这个系统到底帮谁做什么？ / Who is the system for?（第 4–9 页）

**答**　它给学习接触网技术标准的人当查阅助手。读者指定一本标准及其年份，系统整理与问题相关的原文，并让读者打开相应页核对。

**English**　It helps readers study overhead contact system standards. They can ask about a named edition and inspect the original passage behind an answer.

**追问 / Follow-up**　能直接用于现场验收吗？ / Can an engineer use it for acceptance decisions?

限于技术学习与查询。铁路认证、验收和运行决策需要有资质人员按正式文件办理。 / Its scope is learning and document consultation. Certification, acceptance and operational decisions require the authorised procedures and personnel.

### 02　为什么不能直接问 DeepSeek？ / Why add retrieval to DeepSeek?（第 5、9 页）

**答**　同一份标准里就可能有好几个扭矩数值。直接问模型，很难核对它讲的是装配公差还是测试仪精度。加上原文定位，读者能检查模型究竟引用了谁的指标。

**English**　One standard can give several torque values for different objects. Retrieval gives the reader the passage, the edition and the page needed to check which one the model used.

**追问 / Follow-up**　测过裸模型和 RAG 的差值吗？ / Did you measure the gain over a bare model?

本次五组实验研究三种检索和两个控制开关。裸模型对照需要另作实验。 / The five configurations test retrieval and two controls. A numerical gain over a bare model would need a separate comparison.

### 03　为什么选 RAG 而不微调？ / Why choose RAG over fine-tuning?（第 8 页）

**答**　这里最难的是找到指定版本的原话，并在标准更新时换到新资料。RAG 可以更新索引、保留原页位置，无需每次更新模型权重。

**English**　The requirement is to locate wording in a particular edition and update it when a standard changes. An index can be updated while preserving the identities and locations of its sources.

**追问 / Follow-up**　文档会发给外部服务吗？ / What leaves the machine?

原件与密钥保存在本机。在线向量化会发送获准文本，在线生成会发送问题及选中的片段。受限资料必须遵守具体授权。 / Originals and credentials stay local. Enabled cloud services receive permitted text for embedding or the question and selected passages for generation. Document permissions govern those transfers.

### 04　你的研究贡献是什么？ / What is your contribution?（第 8、11–15 页）

**答**　本课题把“能查到、查对版本、证据够不够”拆成三个能单独检验的问题，又把答错的例子追到原页和具体软件行为。成果包括可点击原页的系统、冻结的对照实验，以及能复现的失败记录。

**English**　The project makes retrieval, edition selection and evidence sufficiency separately testable in one traceable system. The deliverables include a source-linked interface, controlled comparisons and failures that can be reproduced.

**追问 / Follow-up**　提出了新基础模型吗？ / Is there a new foundation model?

模型沿用 DeepSeek 和 BGE-M3，贡献落在这个标准查询场景的设计、实证比较和错误定位。 / The system uses existing models. The contribution is the domain-specific design, the comparison and the analysis of failures.

### 05　BM25、Dense、Hybrid 有什么区别？ / How do the three retrievers differ?（第 8、12、19 页）

**答**　BM25 擅长找原文里相同的词，Dense 用向量找意思接近的段落，Hybrid 把两边分数归一化后加权。三者解决的都是先把哪几段交给读者或模型。

**English**　BM25 ranks word matches. Dense ranks passages by embedding similarity. Hybrid combines the two normalised scores. Each chooses the passages available to the next stage.

**追问 / Follow-up**　为什么混合未必更好？ / Why can the combination lose?

标准号、仪器名若已非常精确，意思相近但对象不同的段落也可能被抬高。本实验前五命中是 62、49、61，分母同为 64。64 题均限定了具体版本，不能推断开放全库的效果。 / Exact terms can already be strong, and semantic neighbours can refer to a different object. The observed counts are 62, 49 and 61 out of 64. The mechanism should be checked case by case.

### 06　检索命中与回答正确有什么区别？ / Can the answer still be wrong after a retrieval hit?（第 5、12 页）

**答**　找到了那一页，模型仍可能从页内挑错数值。Hybrid 在 64 道可答题中有 61 道前五包含正确证据，完整回答正确的是 57 道。

**English**　Finding relevant evidence is only one step. Hybrid retrieved gold evidence for 61 of 64 answerable items and gave a fully correct answer for 57.

**追问 / Follow-up**　这能作为两个错误数直接相减吗？ / Can we subtract those two numbers to classify errors?

逐题配对后才能归因。两个总数只表示各自达标的题量。 / Error attribution requires matching the outcomes question by question. The marginal counts describe two different criteria.

### 07　如何验证标准版本？ / How did you test edition handling?（第 13、19 页）

**答**　正式库每系列只有一个年份，开关两组均为零错版。另选 TB/T 2073、2074 的两版条文，八个主题各问两年，带编号和年份时首位命中由 13/16 变为 16/16。这里检验定位，正式问答结果仍是 0/68 对 0/68。

**English**　The main corpus held one edition per family. Both arms produced zero wrong editions. For a separate clause test, the test covered eight topics in two editions each. With identifiers in the text, filtering raised first-place matches from 13 to 16 out of 16. This tested retrieval only.

**追问 / Follow-up**　过滤后全对会不会是因为题太容易？ / Could the design make this too easy?

每年每主题各选一段，过滤会排除另一版。只放正文时，无过滤只中 8/16，八次并列。加入编号与年份后提高到 13/16，没有首位并列。不能把这当作一般场景的准确率。 / There was one target per topic and year. Without a filter, body text alone gave 8/16 with eight ties. Adding identifiers raised that to 13/16 with no top ties. These selected cases cannot establish general accuracy.

### 08　Evidence Gate 能消除幻觉吗？ / What does the Evidence Gate actually establish?（第 13、19 页）

**答**　它只检查问题词语的覆盖度或原始余弦相似度。归档 Hybrid 的 370 段候选有 348 段留下，开关两组仍各有 1/80 个无支持回答。一个门槛无法判断数字、单位和适用条件是否说对。

**English**　The gate checks term coverage or raw cosine similarity. It retained 348 of 370 passages. Both arms still had one unsupported answer in 80. Values, units and applicability require source-based assessment.

**追问 / Follow-up**　为什么保留这个环节？ / Why keep the gate?

它能在候选很弱时停止生成，行为也能被审计。阈值的实际价值要同时看无支持回答和误拒答，本次没有看到这两项改善。 / It provides an auditable early stop. Its value depends on unsupported answers and false refusals. Neither outcome improved here.

### 09　100 道题够吗？ / What can 100 questions establish?（第 11、12、16 页）

**答**　20 道用于选参数，80 道用于比较同一批题上的行为。64 道可答测试题只落在 5 份 PDF，结果能描述这批题。为看覆盖以外的表现，补充检查用四份材料预定了 12 个目标，BM25 命中 9 个。

**English**　Twenty items were for tuning and 80 for testing. The 64 answerable test items draw on five PDFs. A separate diagnostic located nine of 12 predeclared targets in four other documents.

**追问 / Follow-up**　400 次等于 400 道不同的题吗？ / Are there 400 distinct test questions?

是同样的 80 题分别运行 5 种配置。题组才是区间重采样单位。 / The same 80 questions ran in five configurations. Grouped questions are the resampling units for intervals.

### 10　五组比较如何保持公平？ / What makes the five arms comparable?（第 11、19 页）

**答**　同一冻结题集、语料、提示词和模型设置，B1/B2/B3 改检索器，A1 从 B3 关闭年份检查，A2 从 B3 关闭门控。失败的首次记录也进分析。

**English**　The arms share the frozen questions, corpus, prompts and model settings. B1/B2/B3 change retrieval. A1 removes the year check and A2 the gate. Failed first attempts remain in the analysis.

**追问 / Follow-up**　A1、A2 各自保留什么？ / What stays active?

A1 保留标准系列限制。A2 保留提示词、引用校验和错误处理。重复在线请求仍有波动，所以会核对门控前排序。 / A1 retains the family filter. A2 retains the prompt, citation validation and error handling. Online outputs can vary across runs.

### 11　参数怎么选，是否偷看了测试题？ / How were the settings chosen?（第 19 页）

**答**　只用开发集，在 0.25、0.50、0.75 中比较 Hybrid 权重。先看 Recall@5，再看 MRR@5，三个权重在这两项上全都并列，按预设规则取中间值。最终权重 0.50，门控为词项覆盖率至少 0.20 或原始余弦至少 0.50。

**English**　Only development items selected the weight and thresholds. Recall@5, MRR@5 and the middle-weight tie rule selected 0.50. The gate uses coverage of at least 0.20 or raw cosine of at least 0.50.

**追问 / Follow-up**　为什么用成组 bootstrap？ / Why bootstrap groups?

同一事实和相关追问可能并非独立。在 50 个题组上做同组配置的成对抽样，种子 3801、2,000 次，并报告差值区间。 / Related questions can share a fact. The paired bootstrap resampled 50 groups 2,000 times with seed 3801 and reported intervals for differences.

### 12　引用支持率这么高，算是可靠了吗？ / How should we interpret citation support?（第 5、18 页）

**答**　Hybrid 的 140/141 以展示出来且带引用的陈述为分母。某句话得到引用支持，也可能答错了提问对象。还要看整题正确、覆盖、合理拒答和失败。

**English**　Hybrid's 140/141 counts displayed cited claims. A supported statement can address the wrong object. Whole-answer correctness, coverage, refusals and failures add different information.

**追问 / Follow-up**　评分是否独立？ / Was assessment independent?

制题与原文评分使用同一助手工作流，评分时隐藏了配置身份，296 个去重输出元组映射回 400 个首次槽位。专家独立复核仍待进行。 / Preparation and scoring shared an assistant workflow. Configuration labels were masked, and 296 unique tuples mapped to 400 primary slots. Independent expert review remains outstanding.

### 13　这个阶段实际完成了什么？ / What is demonstrably working?（第 9、15、16 页）

**答**　有 25 份文档、3,341 个块和同数向量、可打开原页的界面、冻结的五组实验和逐题评分。12 月从归档重算结果，并在真实浏览器验证来源跳转和多标准追问修复。145 项回归测试通过。

**English**　The system has 25 documents, 3,341 passages and matching vectors, a source-linked interface, frozen runs and item-level grading. The December recheck reproduced the results and exercised the clarification fix. All 145 regression tests passed.

**追问 / Follow-up**　修复后的分数提高了多少？ / What gain followed the fix?

修复验证的是指定交互。正式分数仍归属原来冻结版本，尚无修复后独立对照分数。 / The fix was verified on the interaction. The frozen scores still belong to the original implementation. A new controlled comparison would be required to quantify a gain.

### 14　如果现场断网或 Embedding API 不可用？ / What if a service is unavailable?（第 8、9、15 页）

**答**　可切换 BM25 并关闭生成，在本地展示命中的片段和原页。已存在的文档向量仍在本地，但新的 Dense 查询通常还要得到查询向量。离线回放可用三道真实问题分别展示两种模型的记录。

**English**　BM25 can show local passages and sources with generation disabled. Stored document vectors remain available, but a new Dense query normally still needs a query embedding. Captures of the verified interface are available offline.

**追问 / Follow-up**　系统会把接口错误说成“标准里没有”吗？ / Does a timeout mean the document has no answer?

软件另报接口错误。用本地注入的超时验证了 api_error，证据不足走另一条流程。 / A simulated transport timeout produced api_error. Insufficient evidence follows a separate path.

### 15　“该标准”这样的追问发生了什么？ / How did the follow-up fail?（第 16 页）

**答**　上一轮提了两个标准，冻结版本在指代不清时挑了一本给出表值。现在系统保存原问题并要求选择，读者回复标准号或一个明确选项后继续。若读者明确要比较两本，仍可比较。

**English**　Two standards were active. The frozen run chose one despite the ambiguous reference. The revised interface saves the pending question, asks for a choice and resumes it. An explicit comparison still uses both.

**追问 / Follow-up**　如何说明并非只修了演示语句？ / How was the fix checked beyond one wording?

回归覆盖明确标准、编号选项、同系列不同年份、复数比较及含糊选择。真实浏览器也走过比较、澄清、选定和恢复的连续步骤。 / Regression cases cover explicit identifiers, ordinal choices, years, plural comparisons and unclear replies. A browser also exercised the complete sequence.

### 16　版本资料或 OCR 质量仍不足怎么办？ / What if editions or extraction quality are insufficient?（第 9、13、20 页）

**答**　旧版为扫描件，主实验没有收录。补充研究核对了封面、选定原页和转录节选。扩展正文优先寻找许可可检索版本，按页核对条款、数字及单位，优先选少量确有变化且能定位的条款。四份额外资料中还发现 Word 术语与定义被分段。

**English**　The older editions are scans. Extending beyond the checked metadata requires page-level verification, especially of numbers and units. The separate diagnostic also exposed Word terms split from their definitions.

**追问 / Follow-up**　三个漏检要怎样改？ / How would you investigate the three misses?

分别重看材料名与提问的词差、相邻 Word 段落、PDF 的异常文字层，先锁新题再比较修复前后。 / Examine vocabulary mismatch, adjacent Word paragraphs and the distorted PDF text layer. Predeclare new targets before comparing revisions.

### 17　为什么要保留 9 次失败？ / Why retain the nine failures?（第 11、19 页）

**答**　真实读者第一次遇到引用校验失败，就是一次失败体验。主分析保留这些记录，另外列出九次恢复，以便区分首次可靠性和补救后的表现。

**English**　A failed first response is what the user initially experiences. All nine first-attempt citation failures remain in the primary analysis. Recovery attempts have separate identities.

**追问 / Follow-up**　恢复成功了多少？ / How many retries displayed an answer?

9 次恢复中 5 次可展示，其中 4 次完整正确，另外 4 次未通过引文校验。 / Five retries displayed an answer. Four of those five were fully correct. Four other retries failed citation validation.

### 18　中期以后最值得做的一件事？ / What is the most valuable next step?（第 16 页）

**答**　让独立读者拿原页分别评一批成功、失败和拒答。他能指出制题和解释条件时可能引入的偏差。随后把小规模的条款检索扩展到跨版本完整问答。

**English**　Have an independent reader grade a sample of successful answers, failures and refusals against the original pages. Then extend the small clause test to full answers across editions.

**追问 / Follow-up**　你的工作怎样超出搭界面？ / Where is the research beyond the interface?

界面回答“能否用”，冻结的比较回答“哪种设置在这些问题上更好、证据到哪里为止”。两者由每道题的原页和日志连起来。 / The interface demonstrates use. The frozen comparisons test which choices help under stated conditions. Each question connects them through its source and run record.

### 19　为什么用 Pro，又为什么不把原实验换成 Pro？ / Why introduce Pro but keep the original experiment?（第 15 页）

**答**　原实验固定 Flash 来比较三种检索和两个开关。如果中途换生成模型，变化就很难归因。后来把同样的输入交给 Pro 和 Flash，才可以单独看生成这一环。

**English**　The frozen experiment used Flash to compare retrieval and two safeguards. The study held the passages fixed for a separate comparison of the two generators. This keeps the research questions interpretable.

**追问 / Follow-up**　Pro 的代价呢？ / What was the cost?

请求中位时间从 1.24 秒变成 2.01 秒，按本次用量和高峰未命中单价估算，70 次调用分别约 0.39 和 1.58 元。 / Median request time increased from 1.24 to 2.01 seconds. Estimated peak uncached charges were about 0.39 and 1.58 yuan for seventy calls each.

### 20　为什么分别有 80、70、64 和 140？ / Why do the denominators keep changing?（第 11、15 页）

**答**　80 是原测试题总量。B3 在生成前停了 10 题，因此两个模型各收到了 70 份输入，合计 140 次请求。其中 64 题可答、有目标原句，才能算重合。其余 6 题单独检查拒答。

**English**　Of eighty test items, ten stopped before generation. Both models received seventy prompts, giving one hundred and forty requests. Sixty four prompts had an answer and target text. The remaining six test abstention.

**追问 / Follow-up**　为什么之前是 400？ / Why were there four hundred before?

原实验有五套配置，每套记录八十次首次处理，包括未调用生成模型的槽位。 / Five original configurations each processed eighty questions. A recorded outcome may be an early stop with no generation request.

### 21　56/64 可以算准确率吗？ / Is 56 out of 64 an accuracy score?（第 15、20 页）

**答**　这里只检查可展示引文与目标原句有没有在相同文件和位置共同出现至少八个连续非空白字符。可能引对一段，却漏掉限制条件。要谈完整正确，必须另按事实、数字、单位、方向和条件评分。

**English**　The metric checks for an eight character overlap at the target location after removing whitespace. A matching passage can coexist with a missing condition. Complete correctness requires a separate assessment of every requested fact and condition.

**追问 / Follow-up**　还能报告哪项数字？ / What can you quantify?

同题配对为共同 50、仅 Pro 6、仅 Flash 0、共同未中 8。按 36 个相关组重采样，重合率差为 9.375 个百分点，95% 区间 3.23 到 16.42。 / The paired cells were fifty, six, zero and eight. Resampling thirty six groups gave a 9.375 percentage point difference with a descriptive 95 percent interval of 3.23 to 16.42 points.

### 22　第四十一题答对了为什么还拦截？ / Why withhold an answer that appears correct?（第 5、9 页）

**答**　原页上是正负号，抽取文字成了“士”。模型输出恰好与原页相符，程序只能证明文本和引用能否对上。工程量值的符号很关键，所以新版暂停展示并提供原件放大。这个例子也暴露了误拦截的成本。

**English**　The visible page has a plus or minus sign. Extraction produced a Chinese character. The model recovered the sign, but the program could not verify it from that text. It withheld the answer and exposed the original page. This is a real loss of coverage.

**追问 / Follow-up**　可否一键替换所有“士”？ / Why avoid replacing every occurrence?

真实文本中它可能是汉字。只能在证据充分且经过原件复核时建立局部更正记录。 / It can be a legitimate character. Any local correction needs a verified source and a change record.

### 23　修复为什么不能算成新成绩？ / Why report the spacing fix separately?（第 20 页）

**答**　小数与单位空格的修复来自事后排查。两组各恢复三条展示，只有两条新增目标命中。用同一批输出可以解释机制，新成绩还要用未看过的题检验。

**English**　The fix followed a review of the failures. Each model recovered three displayed answers and two extra matches. This explains the mechanism. An independent estimate needs fresh questions.

**追问 / Follow-up**　哪三道？ / Which three?

004 是断开的小数，051 是速度单位，056 是分钟单位。004 虽能展示，仍未命中目标文字。 / Item 004 involved a split decimal, 051 a speed unit, and 056 minutes. Item 004 still missed the target text.

### 24　怎样证明评测不受自己出题的偏差影响？ / How independent is the assessment?（第 16、21 页）

**答**　目前还无法完全排除。制题和评分共用一个助手工作流，已做两轮原文检查并遮蔽配置。下一步让另一名懂领域的人单独看原页、问题和答案，记录每条分歧。没有取得的专家认可不作宣称。

**English**　I cannot rule out that bias. Question preparation and scoring shared one assistant workflow. Two source checks and hidden configuration labels help. The next step is independent domain review with documented disagreements.

**追问 / Follow-up**　先抽什么样的题？ / What would you sample first?

已经按风险挑出二十题，覆盖术语、量值、版本、歧义和追问，隐藏原分数。另请获准评阅人核对，保留分歧。 / Twenty cases are ready, covering terminology, quantities, editions, ambiguity and follow-ups. A second reader can assess them without seeing the previous scores.

### 25　铁路问答已有研究，你的贡献是什么？ / What does this study add to railway QA?（第 6、22 页）

**答**　高仕斌等在牵引供电综述中指出了版本和证据追溯问题，Russo 等已请铁路工程人员参与规范问答制题。本项目把指定条文命中、年份是否符合要求、证据不足时的动作分开测，并将差异追溯到原页。

**English**　Gao and colleagues discuss version checks in traction power. Russo and colleagues involved engineers in writing questions on railway specifications. The tests separate retrieval, edition choice and abstention, then trace disagreements back to the original clauses.

**追问 / Follow-up**　是否首次提出这套方法？ / Are these mechanisms new?

混合检索和版本感知都有先例。贡献是接触网任务的受控比较和可定位的错误分析。 / Hybrid and version-aware retrieval already exist. My contribution is a controlled comparison and a clause-level diagnosis for this task.

### 26　为什么 61 次命中与 57 次答对相差四次，却有五次命中后答错？ / Why did five hits fail when the totals differ by four?（第 12、22 页）

**答**　两者有 56 道重合。另有 5 道命中但没有完整答对，1 道没命中指定段落却有替代依据。最后两题都没成功。

**English**　Fifty-six questions had both a hit and a correct answer. Five had only a hit. One answer was correct using alternative passages. Two had neither.

**追问 / Follow-up**　替代依据是哪道？ / Which item had alternative evidence?

008 的指定位置是第 6 页定义，第 8 页和第 14 页合起来也说明了安装条件和动态效率。 / In item 008, pages eight and fourteen jointly support the facts in the definition on page six.

### 27　门控删掉 22 段，为什么无依据回答没有减少？ / Why did the gate remove 22 passages without reducing unsupported answers?（第 13 页）

**答**　64 道可答题的 320 段全部通过。删掉的 22 段来自五道不可答题，其中四题提前停止，关掉门控后也会拒答。真正答偏的 050，五段都过了余弦门槛。词义接近，装置却可能不一样。

**English**　All 320 candidates for answerable questions passed. The 22 removed passages came from five unanswerable questions. Four stopped early and would also have been refused after generation. On item 050, all five passed the cosine threshold even though the answer mixed up two devices.

**追问 / Follow-up**　这样就证明门控节省时间吗？ / Does this establish a latency gain?

只观察到少走了四次生成。比较时延还需考虑网络波动与门控开销。 / Four generation calls were avoided on these items. Network variation and screening overhead still matter.

### 28　你认可原来的全部评分吗？ / Would you defend every original grade?（第 21、22 页）

**答**　有值得复核的题。051 只问速度范围，冻结评分还要求说出平稳性。答案覆盖了速度，按原规则仍记为不完整。我保留原分数，把题干与必答点的差异列为待讨论事项。

**English**　Item 051 asks for a speed range. The frozen rubric also requires a smooth-running condition. The answer gives the range and loses credit under that rubric. The review retained the score and flagged the mismatch for review.

**追问 / Follow-up**　能直接更正分数吗？ / Would you change the score now?

保留主分析，在新版本预先调整问题和判定，再独立检验。 / I would preserve the primary analysis and evaluate revised questions and criteria separately.

### 29　另一个人复核二十题能证明全部题目可靠吗？ / Can a second reader validate the entire benchmark using twenty items?（第 16、21 页）

**答**　不能。样本面向已知风险，覆盖 15 个关联组。它用来发现具体分歧，不能当成独立随机样本。当前准备好了样本和界面，实际评阅尚待完成。

**English**　No. The twenty items cover fifteen groups selected for known risks. They are useful for finding disagreements. They cannot estimate agreement across the entire benchmark. The review has been prepared and is still pending.

**追问 / Follow-up**　学生自查算独立验证吗？ / Would your own check count as independent?

见过原结果后做的自查单列。另一位读者需在权限允许下独立核查并保存原判断。 / Self-checks after seeing the results are separate from a second authorised reader's independent judgement.

### 30　如果我要旧版，为什么不能优先返回最新版？ / Why not always use the latest standard?（第 6、13 页）

**答**　查指定年份与判断当前生效版本是两个问题。用户可为学习或对照查旧版。未收录时系统应说明缺失，不能悄悄换成其他版本。

**English**　A reader may explicitly request an older edition for comparison. Selecting that edition differs from deciding which regulation currently applies. If the edition is unavailable, the system should say so.

**追问 / Follow-up**　怎样做真正有区分度的版本检验？ / What would make the test informative?

两正式版同时入库，先标记改过与未改条款，分别点名旧版和新版。保持系列过滤，对比年份开关。 / Admit both editions, label changed and unchanged clauses in advance and ask in both directions. Keep the family fixed while toggling the year check.

### 31　教学参考程序已经有混合检索，哪些是这个项目新增的？ / What goes beyond the teaching example?（第 8、11、21 页）

**答**　参考程序已有在线接口、切块、混合排序和对话。这个项目增加了版本澄清、来源回查和证据检查，并用固定题集和五种配置追踪每道题的失败原因。个人承担了哪些步骤，需要按实际记录说明。

**English**　The teaching example already included retrieval and dialogue. This project adds edition handling, source inspection, evidence checks and a five-configuration evaluation. My personal role must match the records.

**追问 / Follow-up**　怎样证明确实理解了代码？ / How would you demonstrate your understanding?

用 041 解释两个候选分数如何翻转，再演示 079 选择标准后如何恢复原问题。不要把现有模块清单当作个人编写证明。 / Walk through the two scores in 041 and the clarification flow in 079. A module list alone does not establish authorship.

### 32　请现场算一下，为什么 041 的两个段落会交换顺序？ / Can you calculate the ranking on item 041?（第 5、19 页）

**答**　精度段的归一化关键词分是一，向量分约 0.746，平均得 0.873。偏差段是 0.717 和一，平均约 0.859。两段相差约 0.014，所以在混合组里精度段排第一。

**English**　With equal weights, the accuracy passage averages 1 and 0.746, giving 0.873. The tolerance passage averages 0.717 and 1, giving about 0.859. The difference is small.

**追问 / Follow-up**　把 0.746 拿去跟余弦阈值比较可以吗？ / Can 0.746 be compared with the gate threshold?

不可以。0.746 是归一化后的融合输入，门控用的是原始余弦，这一段约为 0.657。 / No. The gate checks the raw cosine, about 0.657 for that passage. Fusion uses the scaled score.

### 33　有三千多段，为什么关键词就能赢？ / Why did BM25 perform well here?（第 12、22 页）

**答**　每道可答题其实只在一份标准内找。52 题明确指定，12 题从上文继承。精确术语可能有利于关键词匹配，但语料特点还需用改写提问来验证。混合比关键词只少命中一题。

**English**　The search was already restricted to one document per item. Fifty-two questions named it and twelve inherited it. Exact terminology may help BM25. The observed gap was one target.

**追问 / Follow-up**　那混合还有研究价值吗？ / Why study Hybrid at all?

它相对 Dense 新增 13 个命中、丢 1 个，说明两路排序在这批题上存在互补和冲突。与 BM25 的差值区间含零，不能断言普遍优劣。 / Hybrid gained 13 and lost one against Dense. Its difference interval versus BM25 includes zero.

### 34　评委换一种写法输入旧版，系统会怎样？ / How does the demo handle edition variants?（第 8、16 页）

**答**　演示版把全角和半角连接符都识别为版次分隔符。缺少 2010 版时会说明缺版。单独问“按 2010 版”而没有标准范围会先澄清。追问两个年份也会先区分比较和二选一。

**English**　Both hyphen forms preserve the year. A missing edition stops retrieval, a missing standard triggers clarification and an explicit comparison preserves both years.

**追问 / Follow-up**　新增测试会不会提高论文里的成绩？ / Do the new tests improve the study scores?

软件回归验证处理规则。11 月的 400 个首次结果保持原样，换版后如需报告新性能，必须另立测试。 / The regression tests exercise software behaviour. The 400 original observations remain unchanged.

### 35　人工智能助手具体参与了什么？ / Where did AI assistance enter the work?（第 11、21 页）

**答**　除了系统调用模型生成回答，Codex 还参与了开发、制题、原文核查、遮蔽配置后的评分和材料整理。开题原计划人工核查，实际执行与计划有差异。现有结果需要披露这一限制。

**English**　Codex assisted with development, question preparation, source checks, scoring and drafting. This departs from the proposed human review. Independent assessment is still pending.

**追问 / Follow-up**　如何降低同一助手带来的偏差？ / How would you reduce shared reviewer bias?

让有权查看资料的另一位读者先独立查看 20 个样例，保留原判和分歧，再讨论争议。样例偏重困难项，不能推算全体一致率。 / A second authorised reader should record independent judgements before discussion. This targeted sample cannot establish overall agreement.

### 36　能否把会话导出直接发给别人？ / Can the session export be shared freely?（第 8、16 页）

**答**　程序减少了导出的原文，每条引文最多 80 字符，每轮合计最多 240 字符，附原长、截断标记与指纹。导出仍有问题和答案，分享前要核对内容与授权。

**English**　Quotes are capped at 80 characters each and 240 per turn. Questions and answers remain visible. Check the contents and permissions before sharing.

**追问 / Follow-up**　指纹有什么用？ / What does the hash establish?

有原始引文的人可以重算指纹核对文本是否一致。它本身不能证明引文支持回答，也不代表已经获准传播。 / A hash helps match text to an original. It cannot establish semantic support or permission to distribute it.

本册与主讲页和五张备问页配套。计算细节见[项目原理与代码学习手册](项目原理与代码学习手册.pdf)。只有有凭据的本人工作才能作为个人贡献陈述。
