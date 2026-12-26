"""Single source for the January midterm talk, PowerPoint notes and offline practice."""
from pathlib import Path

# Title, target seconds (including the slide change), English, Chinese, delivery cue, source locator.
ROWS = [
("Midterm presentation", 12,
"Good morning. I’m Junkai Huang. I’ll show how my system answers two questions about the same railway test.",
"各位老师好，我是黄俊凯。我做的是接触网标准问答系统。我先用同一个试验的两个问题，展示目前系统能做到什么。",
"目视评委。下午场改说 Good afternoon。直接切换到系统实例。",
"Project title and objectives. ELEC3801 Project Proposal Form, pp. 1–2. SWJTU presentation template, cover."),
("A working system for 25 standards", 36,
"I indexed twenty-five standards from fifteen files. Here a reader asks how to tighten a bolt during a torque test. The system says to apply torque slowly and check the parts for damage or deformation. Clicking the citation opens clause three point four on page six. The reader can check the wording directly.",
"我把十五个文件中的二十五份标准建成了索引。读者问，做紧固力矩试验时，螺栓应该怎样拧紧？系统回答要缓慢施加力矩，并检查零部件有无破损、变形等情况。点开引用，就能在 PDF 第六页看到第 3.4 条，直接核对原文。",
"先指绿色回答，再指原文中的“缓慢施加”。这是 12 月 Pro 回放，主实验用 Flash。",
"TB/T 2074-2020, clause 3.4, PDF p. 6 (printed p. 2). December V4 Pro replay, test-003. Corpus manifest and closing-v1 index. English wording summarises the Chinese text."),
("When a symbol needs a second look", 39,
"Now the reader asks how accurate the torque tester must be. Hybrid search found the right clause. But look at the sign before three percent. The PDF shows plus or minus. The extracted text contains a Chinese character. The original answer matched the page. A later check withheld it and asked the reader to verify the source. That caution has a cost.",
"同一个试验，再问扭矩测试仪的精度。混合检索找对了条款，但请看百分之三前面的符号。原件是正负号，提取文本却是汉字“士”。首次回答和原页相符，后来新增的量值检查在回放时暂缓显示答案，请读者核对原件。这说明谨慎也会有代价。",
"指两个符号和橙色提示。原文完整要求是“精度优于±3%”。后加的检查没有改写首轮结果。",
"TB/T 2074-2020, clause 5.6.2, PDF p. 10 (printed p. 6). Frozen B3 test-041 and December V4 Pro screen replay. Shown for source comparison only."),
("How I tested five configurations", 44,
"I used twenty questions to choose settings. Then I ran the same eighty test questions five ways with DeepSeek Flash. BM25 matches keywords. Dense searches by meaning. Hybrid combines both. I also turned off the edition check or the Evidence Gate, one at a time. All four hundred first attempts count. The same AI assistant drafted questions and scored answers with configuration names hidden. These scores are provisional.",
"我用二十道开发题选择参数，再用 DeepSeek Flash 对同一批八十道测试题运行五种配置。BM25 匹配关键词，Dense 匹配语义，Hybrid 结合两者。再以混合检索为基准，分别关闭版本检查和证据门控。四百次首次运行全部保留。同一个 AI 助手参与出题和初评，评分时隐藏了配置名。这些分数仍是初评。",
"依次指前三行、最后两行。九次引用失败计入首次结果，九次重试另存。配置遮蔽无法排除同源偏差。",
"Proposal, pp. 2–3, O3–O4. closing-v1 manifest, calibration.json and first-attempt results. grading_audit.json. A1 retains family filtering. A2 retains the prompt, citation checks and error handling."),
("RQ1    Which search found the right passage?", 41,
"I counted a hit when the reference passage appeared in the first five results, before screening. All sixty-four answerable questions specified a standard and edition. BM25 led Hybrid by one hit. In a separate check, I used everyday wording without the standard number. Hybrid found nine of twelve passages, compared with two for BM25. These twelve examples suggest when semantic search might help.",
"我把筛选前的前五条结果中出现指定证据记为命中。主测试的六十四道可答题都已确定标准和年份，BM25 比混合检索多命中一道。另做了一组补充检查，问题换成口语说法且不给标准编号，混合检索命中十二道中的九道，BM25 命中两道。这十二个例子提示了语义检索可能有帮助的场景。",
"先读左图分母，再读右图。两组题不同，不能相减。主测中 52 题明示范围、12 题从对话继承。",
"Frozen top-five positions and evidence units, 64 answerable tests. December 26 supplementary retrieval protocol, rankings.csv, 12 open-plain queries. See slide 10 for all four conditions."),
("RQ2    Did filtering prevent wrong-edition answers?", 37,
"Both settings gave zero wrong-edition answers. Only one edition per family was searchable, so this cannot establish a reduction. The filter did stop four missing-edition requests before generation. I also tested excerpts from two editions. For clause three point eight, the filter changed the first result from a transmission test to the requested fatigue test.",
"两组都没有错版作答。主库每个系列只有一个可检索版本，所以不能证明错版率下降。能看到的是，缺版的四个请求都在生成前停了下来。我又用两版条文节选做检索。以第 3.8 条为例，开启过滤后，首位结果从旧版传动效率试验变成了所要求的新版吊弦疲劳试验。",
"先指 0/68，再指 4/4。右侧是另做的带编号和年份的 BM25 条文定位，未测生成。",
"editions.csv, B3 and A1. clause_result.json, identifier_prefix, E2020. TB/T 2073 and 2074 (2010 and 2020), 8 topics and 16 queries. Text without identifiers yielded 8/16 versus 16/16 with eight top-score ties before filtering."),
("RQ3    Did screening reduce unsupported answers?", 38,
"The Evidence Gate screens passages before the model writes. If none pass, the system stops. With the gate on, the model received four fewer calls. Both settings still produced the same unsupported answer. It gave the correct limit for the requested device, then added a stricter condition for another device. Both numbers appear on the same page.",
"证据门控在模型生成前筛选段落，没有一段通过就停止。开启门控后，模型少收到四次调用。两组仍出现同一条无依据回答。回答先给出了所问装置的正确下限，又加上了另一种装置更严格的条件。两个数就在同一页。",
"指着 ≥ 和 > 解释恰好 600 毫米是否满足条件。第 050 题五段都通过，相关性不能保证对象匹配。",
"TB/T 2180-2018, PDF p. 8, clauses 4.10.5 and 4.10.11.2. B3 and A2 test-050. analysis.json, generated_slots. First attempts and provisional support grades. Fixed-list replay appears on slide 11."),
("What the tests show and what remains", 28,
"The system makes answers traceable. Checking the right device still matters. I’ll verify all one hundred questions and rescore two hundred and ninety-six records. Repeated answers with identical evidence for the same question share one record. I’ll report how my decisions change the results. Thank you.",
"系统能让人查到回答的依据，但仍要核对适用设备。下一步我要核对全部一百道题，重评二百九十六条记录。同一道题如果回答和证据等完全一致，就共用一条评分。我会报告改判对结果的影响。谢谢各位老师。",
"在第 8 页停留。问到评分跳到第 12 页。本人已看过原结果，不能称为独立评阅。",
"Proposal O3–O5, grading_audit.json and the single-student retrospective review plan. No completed personal scoring or independent second review is claimed."),
("How the current system works", 0,
"The offline index keeps the standard, edition and source location for each passage. At query time, the system resolves context, checks the requested edition and ranks the passages. It screens candidates before generation. It checks citations and quantities after generation, then lets the reader open the source.",
"离线索引给段落保存标准编号、版本和位置，PDF 按文件页，DOCX 按段落或表格行。在线先处理上下文和版次，再检索、门控。DeepSeek 生成后还要核验引用，现行版再核对量值。缺版直接提示，含糊时先澄清。用途限于标准学习和查阅，不能用于工程认证或运营决策。",
"先解释生成前的筛选，再解释生成后的检查。量值检查属于后续版本。",
"OCS QA 0.2.0, documents.py, dialogue.py, retrieval.py, grounding.py and quantities.py. December interface. Proposal O1–O2."),
("Hybrid weights and the 48 extra queries", 0,
"The three weights tied on both development metrics, so I used the predefined tie-break. In the later diagnostic, I tested four forms of each of twelve questions. The same facts appear in all four rows.",
"三个权重在开发集的 Recall@5 和 MRR@5 上均并列，按预定规则选 0.50。12 月另选十二个事实，每个事实以专业或口语、含或不含编号年份各问一次。四行来自同一批事实，不能当作四十八个独立样本。原主测试与补充测试也不能合并。",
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
