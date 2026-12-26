"""Single source for the January midterm talk, PowerPoint notes and offline practice."""
from pathlib import Path

# Title, target seconds (including the slide change), English, Chinese, delivery cue, source locator.
ROWS = [
("Midterm presentation", 12,
"Good morning. I’m Junkai Huang. I’ll show how my system answers two questions about the same railway test.",
"各位老师好，我是黄俊凯。我做的是接触网标准问答系统。我先用同一个试验的两个问题，展示目前系统能做到什么。",
"目视评委。下午场改说 Good afternoon。直接切换到系统实例。",
"Project title and objectives. ELEC3801 Project Proposal Form, pp. 1–2. SWJTU presentation template, cover."),
("A working system for 25 standards", 33,
"I indexed twenty-five standards from fifteen files. My system checks the edition and sends relevant passages to DeepSeek. Here the reader asks how to tighten a bolt. The answer says to apply torque slowly and check for damage or deformation. Clicking the citation opens clause three point four on page six.",
"我把十五个文件中的二十五份标准建成索引。系统先核对版本，再把检索到的相关段落交给 DeepSeek。这里，读者问螺栓怎么拧。系统回答要缓慢施加力矩，再检查有没有破损或变形。点击引用，就能在 PDF 第六页看到第 3.4 条。",
"先指绿色回答，再指下方原文中的“缓慢施加”。右侧英文是摘要。截图用 12 月 Pro 回放，11 月主实验用 Flash。",
"TB/T 2074-2020, clause 3.4, PDF p. 6 (printed p. 2). December V4 Pro replay, test-003. Corpus manifest and closing-v1 index. English wording summarises the Chinese text."),
("When a symbol needs a second look", 38,
"What about the torque tester? The standard requires accuracy better than plus or minus three percent. Search found the clause, but extraction turned the sign into a Chinese character. In December, the interface asked the reader to check the PDF. I also ran the new check on November’s saved Flash answer. It flagged that answer too, even though it was correct.",
"再问扭矩测试仪精度。原文要求“精度优于正负百分之三”。系统找对了条款，但提取文本把正负号变成了汉字“士”。右边是十二月的界面，它提示读者核对 PDF。我又让新增的检查直接复检十一月已保存的 Flash 回答。那条回答虽然正确，也被标记了。",
"依次指 ±、“士”和右侧提示。下方数字对应 B3 曾显示的 64 份回复，其中 62 份来自可答题，2 份为不可答题的部分答复。暂缓的 12 份中，9 份初评正确。12 份涉及符号 7、量值 3、区间 1、设备 1。复检未再调用 Flash。",
"TB/T 2074-2020, clause 5.6.2, PDF p. 10 (printed p. 6). Archived B3 test-041, display-population.csv and replay-population.json. December V4 Pro test-041 is a separate interface replay. See paired_result.json."),
("How I tested five configurations", 44,
"I chose settings on twenty questions, then ran the same eighty test questions five ways with DeepSeek Flash. BM25 matches keywords. Dense searches by meaning. Hybrid combines both. I turned off the edition check or the Evidence Gate, one at a time. All four hundred first attempts count. The same AI assistant drafted questions and scored answers with configuration names hidden. Those scores are provisional.",
"我用二十道开发题选择参数，再用 DeepSeek Flash 对同一批八十道测试题运行五种配置。BM25 匹配关键词，Dense 匹配语义，Hybrid 结合两者。再以混合检索为基准，分别关闭版本检查和证据门控。四百次首次运行全部保留。同一个 AI 助手参与出题和初评，评分时隐藏了配置名。这些分数仍是初评。",
"依次指前三行、最后两行。九次引用失败计入首次结果，九次重试另存。配置遮蔽无法排除同源偏差。",
"Proposal, pp. 2–3, O3–O4. closing-v1 manifest, calibration.json and first-attempt results. grading_audit.json. A1 retains family filtering. A2 retains the prompt, citation checks and error handling."),
("RQ1    Which search found the right passage?", 40,
"First, did Hybrid find more evidence? I counted a hit if the reference passage appeared in the top five. The system knew the standard and edition for all sixty-four answerable questions. BM25 beat Hybrid by one hit. I then selected twelve facts from four other standards. With everyday wording and no number or year, Hybrid found nine and BM25 found two. The two sets cover different standards.",
"第一，混合检索能多找到证据吗？前五条里有指定证据就算命中。主测试六十四道可答题都知道标准和版本，BM25 比混合检索多命中一道。后来我从另外四份标准中选了十二个事实，换成日常说法，不给编号和年份。混合检索命中九道，BM25 命中两道。两批题的构成不同，不能直接归因。",
"左图 52 题明示，12 题继承对话。右图是事后选题。看第 10 页最后两行，同一批事实、同样不带编号年份，改成口语时 BM25 从 10 降到 2。取消编号年份还会扩大检索范围。",
"Frozen top-five positions and evidence units, 64 answerable tests. December 26 supplementary retrieval protocol, rankings.csv, 12 open-plain queries. See slide 10 for all four conditions."),
("RQ2    Did filtering prevent wrong-edition answers?", 35,
"Second, did edition filtering help? Neither setting produced a wrong-edition answer. Only one edition per family was searchable. The filter stopped four requests for missing editions before search. Without it, the model declined all four. In a separate test on excerpts from two editions, filtering moved the requested fatigue test to first place.",
"第二，版本过滤有没有帮助？两组都没出现错版作答。主库每个系列只能检索一个版本。过滤器在检索前拦住四次缺版请求。关掉以后，模型也拒绝了这四次。另用两版条文节选做检索，过滤后，要求的吊弦疲劳试验才排到第一。",
"先指 0/68，再指 065–068。A1 保留标准系列。右图是另做的 BM25 条款定位，未测生成。第 3.8 条从旧版传动效率试验切到所问新版吊弦疲劳试验。",
"editions.csv, B3 and A1. clause_result.json, identifier_prefix, E2020. TB/T 2073 and 2074 (2010 and 2020), 8 topics and 16 queries. Text without identifiers yielded 8/16 versus 16/16 with eight top-score ties before filtering."),
("RQ3    Did screening reduce unsupported answers?", 38,
"Third, did the Evidence Gate prevent unsupported answers? It stops generation if no passage looks relevant. It saved four calls on questions outside the standards, including tomorrow’s weather. Both settings still made the same mistake. The answer gave the right limit for one device, then added a rule for another. At exactly six hundred millimetres, only the first condition is met.",
"第三，证据门控能减少无依据回答吗？没有相关段落通过时，它会停止生成。它少调了四次模型，省下的是问明天天气这类标准以外的问题。两组却都犯了同一个错。回答先给出所问装置的正确下限，又加了另一个装置的条件。恰好六百毫米时，只满足第一条。",
"指 ≥ 和 >。050 的五段都过了门控。072–075 没有指定版本，是检索后才停的。065–068 指定了缺失版本，在检索前停。两组都没有误拒，14/16 含恰当拒答和澄清。",
"TB/T 2180-2018, PDF p. 8, clauses 4.10.5 and 4.10.11.2. B3 and A2 test-050. analysis.json, generated_slots. First attempts and provisional support grades. Fixed-list replay appears on slide 11."),
("What the tests show and what remains", 35,
"I can now trace an answer back to its source. I still need to check whether the source supports every claim. Identical outputs for the same question can share a grade. By week twenty, I aim to verify all one hundred questions and rescore all two hundred and ninety-six records. I’ll report any changes. Thank you.",
"现在，系统能把回答追溯到原文。剩下的关键是核实原文是否支持回答里的每一项说法。同一题的输出和证据等都相同时可以共用评分。我计划到第二十周核对全部一百道题，重评二百九十六条记录，并报告改判的影响。谢谢各位老师。",
"停在本页接受提问。第 12 页解释 240 条单次和 56 条共享评分。“第 20 周”是对齐评估节点的复核目标，未声称已完成。本人已看过原结果，不能称为独立复评。",
"Proposal O3–O5, grading_audit.json and the single-student retrospective review plan. No completed personal scoring or independent second review is claimed."),
("How the current system works", 0,
"I indexed each passage with its standard, edition and source location. My system resolves follow-up questions and checks the requested edition before search. It screens passages before generation, then checks citations. The later version also checks quantities. The software passed 249 automated tests and 21 browser checks.",
"索引保存段落的标准编号、版本和位置。PDF 记录文件页，DOCX 记录段落或表格行。在线先处理追问和版次，再检索、门控。生成后校验引用，后续版本还会检查量值。程序通过了 249 项自动化测试和 21 项浏览器检查。这些检查验证工程行为，不能当作回答正确率。",
"先解释生成前的筛选，再解释生成后的检查。量值检查属于后续版本。",
"OCS QA 0.2.0, documents.py, dialogue.py, retrieval.py, grounding.py and quantities.py. December interface. Proposal O1–O2. Local checks in software.json and browser.json."),
("Hybrid weights and the 48 extra queries", 0,
"The three weights tied on both development measures. I followed the predefined rule and chose one half. In the last two rows, the facts and search scope stay fixed. Switching to everyday wording cuts BM25 hits from ten to two. Removing the identifier also changes the search scope.",
"三个混合权重在开发集的 Recall@5 和 MRR@5 上均并列，按预定规则选 0.50。后两行保持十二个事实和无编号的检索范围相同，只换成口语，BM25 命中数从十降到二。四行不能当作四十八个独立样本。移除编号和年份还会扩大检索范围。",
"008 的混合检索没命中指定的第 6 页，但引用第 8、14 页仍获初评正确。命中指定位置和回答正确是两回事。",
"closing-v1 calibration.json and weight trials. rankings.csv, 12 anchors in four conditions. item_checks.json, test-008. Paired bootstrap on 50 groups with seed 3801 and 2,000 resamples."),
("What the Evidence Gate can filter", 0,
"A passage passes if it meets either available threshold. BM25 has no vector score, so it uses term coverage alone. Replaying the gate on each saved ranking isolates which passages it removes. It does not generate fresh answers.",
"覆盖率达 0.20 或原始余弦相似度达 0.50 即通过。B1 没有余弦分，只看覆盖率。十二组阈值在开发集比较，开发段落的 152 项相关性标签由助手初评。分别固定 B3、A2 当时的候选列表重放门控，两组计数一样。可答题 320 个段次全保留，不可答题 50 个段次保留 28 个。未走检索的题不会贡献候选。",
"006、069 的首轮排序不同。另有 67 对重建输入一致，其中 27 对展示文本不同，不能把所有变化归因于门控。",
"closing-v1 calibration.json. B1, B3 and A2 candidate scores. midterm_checks.py fixed-list replay. analysis.json, gate and paired_inputs. No generation during that replay."),
("First attempts and provisional scores", 0,
"All four hundred attempts count. A shared grade requires the same question, answer, claims, ordered evidence and status. Two hundred and forty records each cover one run. Fifty-six records cover the other one hundred and sixty runs. Masking configuration names cannot remove bias from a common author and grader.",
"400 次首次记录全部保留。同一题号和快照下，回答、主张、按序的证据内容和位置、状态都一致才共享评分。240 条各覆盖一次，56 条覆盖 160 次，合计 296 条、534 条主张。9 次引用失败留在主分析，另存 9 次重试。初评同源，后续是本人单人事后复核。第 008 题也说明指定页没命中，其他页仍可能支撑回答。",
"对比 B3 与 B1，召回差为负 1.56 个百分点，95% 区间为负 4.35 到 0。对 B2 为正 18.75，区间为正 6.90 到 32.00。引用支持按有引用的主张计。",
"measured_results.json, configurations and paired_comparisons. grading_audit.json, all 296 masked records. Comparison compatibility check covers 534 claims. Nine retries excluded."),
("Flash and Pro on the same inputs", 0,
"I replayed seventy inputs with each model. Pro matched six more target quotations on the sixty-four answerable questions. It also took longer. Quotation matches alone cannot tell us whether an answer is correct.",
"两个模型各重放七十条固定输入。六十四道可回答题中，Pro 的目标引文匹配数多六条，但生成耗时中位数也更长。引文匹配不代表语义正确，不能据此主张准确率更高。该比较与主实验的四百次首次记录分开。",
"这组回放解释第 2、3 页界面的模型标识，不替换主实验的 Flash。",
"December paired_result.json, Flash and V4 Pro. Quotation match denominator 64. Generation latency in seconds. Separate from the November experiment.")
]
PLAN = [r[1] for r in ROWS[:8]]
assert len(ROWS) == 13 and sum(PLAN) == 275
assert all('|' not in v and '\n' not in v for row in ROWS for v in row if isinstance(v,str))


def script():
    sections = ["# 中期答辩逐页双语讲稿",
        "英文汇报 8 页，排练目标 4 分 35 秒，余下 25 秒用于现场停顿。中文为对照稿。第 8 页结束后再按需打开第 9–13 页。"]
    t = 0
    for i,(title,sec,en,zh,cue,source) in enumerate(ROWS,1):
        span = f"{t//60}:{t%60:02} 起，{sec} 秒" if sec else "仅供问答"
        sections.extend([f"## 第 {i} 页　{title}（{span}）", en, zh, "**现场提示**　"+cue, "**核对依据**　"+source])
        t += sec
    return "\n\n".join(sections)+"\n"
