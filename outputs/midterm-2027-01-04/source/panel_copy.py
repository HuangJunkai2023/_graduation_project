"""Single source for the January midterm talk, PowerPoint notes and offline practice."""

# Title, target seconds (including the slide change), English, Chinese, delivery cue, source locator.
ROWS = [
("Midterm presentation", 16,
"Good morning. I’m Junkai Huang. My system answers questions about railway overhead line standards. If it cites the right page, can we trust the answer?",
"各位老师好，我是黄俊凯。我做了一套接触网标准问答系统。今天我想请大家一起看一个问题。如果系统引用的页码是对的，答案就一定可信吗？",
"问完停半拍，让评委带着这个问题看两个例子。下午场改用 Good afternoon。",
"Project title and objectives. ELEC3801 Project Proposal Form, pp. 1–2. SWJTU presentation template, cover."),
("A working system for 25 standards", 28,
"I indexed twenty-five standards. How should I tighten a bolt during a torque test? My system sends relevant passages from the requested edition to DeepSeek. The green answer says to apply torque slowly and check for damage. Click the citation, and both instructions appear on page six.",
"我把二十五份标准建成了索引。这里，读者想知道做紧固力矩试验时，螺栓该怎么拧。系统先找到指定版本，再把相关段落交给 DeepSeek。绿色回答里说，要缓慢施加力矩，还要检查有没有破损。点开引用，翻到 PDF 第六页，这两点在原文里都能找到。",
"先指左上绿色回答，再指下面第 3.4 条中的“缓慢施加”和“破损”。右边是英文节译。截图来自 12 月 Pro 回放。",
"TB/T 2074-2020, clause 3.4, PDF p. 6 (printed p. 2). December V4 Pro replay, test-003. Corpus manifest and closing-v1 index. English wording summarises the Chinese text."),
("When a symbol needs a second look", 47,
"How accurate must the tester be? The PDF says “better than plus or minus three percent”. In November, Flash got it right. But look at the sign. During text extraction, it became a Chinese character. My new check compared the saved answer with that faulty text. The symbols didn’t match, so it blocked a correct answer. In a separate December replay, the warning tells readers to check the PDF. Of twelve replies blocked overall, nine had initially been marked correct.",
"同一个试验，再问扭矩测试仪要多准。原文要求“精度优于正负百分之三”。十一月，Flash 答对了。可大家看这个正负号，程序提取文字时，把它读成了汉字“士”。后来我加了一道检查，拿保存的答案和提取出的文字核对。偏偏这份文字已经读错了。符号对不上，正确答案也被拦住了。右边是十二月另一次回放，提示读者去核对原件。整套检查一共暂缓了十二条回复，其中九条原本初评正确。",
"指上方原文、左侧两个符号、右侧提示，最后看底栏。复检直接用 11 月的 Flash 存档，右图是 12 月单独的 Pro 回放。64 份曾展示的回复含 62 份可答题回复和 2 份不可答题的部分回复。",
"TB/T 2074-2020, clause 5.6.2, PDF p. 10. Archived B3 test-041 and display-population.csv. Later checks on 64 displayed replies flagged 7 symbol, 3 quantity, 1 range and 1 device issue. The V4 Pro screenshot is from a separate December replay (paired_result.json)."),
("How I tested five configurations", 38,
"That check runs after generation. My main experiment tested three steps before Flash answers. I used twenty questions to choose settings, then ran eighty more five ways. That’s four hundred first attempts. I compared three search methods. Then I kept Hybrid and switched off either the edition filter or the Evidence Gate. The same AI assistant drafted the questions and graded the answers, so the scores are provisional.",
"刚才核对的是已经生成的答案。主实验研究的是 Flash 回答之前的几个步骤。我先用二十道题选参数，再把另外八十道题用五种配置各跑一遍，一共四百次首次运行。前三组比较检索方法，后两组保留混合检索，分别关掉版本过滤和证据门控。同一个 AI 助手参与了出题和评分，所以这些分数仍是初评。",
"指 B3 为参照。A1 保留标准系列，关闭版次检查。A2 只关门控。400 次首次运行包括 9 次引用失败。评分时隐藏配置名，仍有同源偏差。",
"Proposal, pp. 2–3, O3–O4. closing-v1 manifest, calibration.json and first-attempt results. grading_audit.json. A1 retains family filtering. A2 retains the prompt, citation checks and error handling."),
("RQ1    Which search found the right passage?", 39,
"First, I counted a hit if the right passage appeared in the top five. BM25 uses keywords. Dense searches by meaning. Hybrid combines them. With a known standard and year, BM25 led Hybrid by one hit. On twelve everyday questions without a standard number or year, Hybrid found nine passages and BM25 found two. The standards differed too, so wording alone may not explain the change.",
"第一，哪种方法能在前五条结果里找到指定的那一段？BM25 靠关键词，Dense 看意思，Hybrid 把两者结合起来。知道标准编号和年份时，BM25 比混合检索多命中一道。右边这十二道题用了日常说法，也没给编号和年份。这次混合检索命中九道，BM25 只命中两道。不过两批题用的标准也换了，不能把差距全归到问法上。",
"先看左图的 64 题，再看右图的 12 题。若追问语义为何会错，指页底。041 问精度，Dense 找到的却是以牛米为单位的扭矩允许误差。",
"November Recall@5, measured_results.json, B1–B3. Of 64 answerable questions, 52 named the scope and 12 inherited it. December rankings.csv, 12 open-plain queries. Slide 10 holds facts and scope fixed in the last two rows."),
("RQ2    Did filtering prevent wrong-edition answers?", 40,
"Next, why were there no wrong-edition answers? Only one edition per standard was searchable. The filter stopped four requests for missing editions. Without it, Flash declined all four anyway. I then tested excerpts from two editions. Here, one clause number refers to different tests. Filtering put the requested fatigue test first. This shows better retrieval. Its effect on answers remains unclear.",
"第二，为什么开关版本过滤，错版回答都是零？主库里每个系列只有一个版本可以检索。四次请求的版本没收录，开着过滤时，系统提前拦住了。关掉过滤，Flash 也都拒答了。于是我把两个版本的节选放到一起检索。同样的条款号，两版讲的却是不同试验。开了过滤，所问的吊弦疲劳试验才排到第一。这一组只测了条文定位，还不能说明错版回答会减少。",
"先指左侧 0/68，再指右侧第 3.8 条。左侧含 64 次有对应版和 4 次缺版。右图首位正确从 13/16 到 16/16，只测条文检索。",
"editions.csv, B3 and A1. clause_result.json, identifier_prefix, E2020. TB/T 2073 and 2074 (2010 and 2020), 8 topics and 16 queries. Text without identifiers yielded 8/16 versus 16/16 with eight top-score ties before filtering."),
("RQ3    Did screening reduce unsupported answers?", 36,
"Finally, the Evidence Gate skips generation if no passage looks relevant. It saved four calls on questions like tomorrow’s weather. Yet both settings made the same mistake. The reader asked about the device in green. Exactly six hundred millimetres is enough. The answer added the red rule requiring more than six hundred. It looked relevant, but it covered another device on the same page.",
"最后看证据门控。如果没有一段内容看起来相关，系统就不生成答案。遇到问明天天气这类问题，它一共省了四次调用。可门控开着和关着，系统都犯了同一个错。读者问的是绿色这台装置，恰好六百毫米就符合要求。回答却又加上了红色那条规定，必须大于六百。两段文字看起来都相关，第二段说的却是同一页上的另一种装置。",
"先指 70 和 74，再指 ≥ 与 >。绿字对应导线拨线装置，红字对应抬拨线装置。072–075 是检索后停止，和缺版的 065–068 不重叠。",
"TB/T 2180-2018, PDF p. 8, clauses 4.10.5 and 4.10.11.2. B3 and A2 test-050. analysis.json, generated_slots. First attempts and provisional support grades. Fixed-list replay appears on slide 11."),
("What the tests show and what remains", 31,
"So the right page alone isn’t enough. We still need to check each symbol and ask which device the rule covers. By week twenty, I plan to check all one hundred questions against the originals. Identical results on the same question share a grade, leaving two hundred and ninety-six records to rescore. I’ll report any changes. Thank you.",
"回到开头的问题，光是页码对了，还不够。我们还得核对符号有没有读错，条款说的到底是哪一种装置。我计划到第二十周，逐题对照原文核查一百道题。同一道题上，回答和证据等完全一致的结果共用一次评分，所以我需要重评二百九十六条记录。我会把复核对结论的影响写进报告。谢谢各位老师。",
"指向右栏，强调复核是计划。第 21 周准备初稿和视频，第 24 周终检提交。在本页停留，问答时按问题打开对应备答页。",
"Proposal O3–O5, grading_audit.json and the single-student retrospective review plan. No completed personal scoring or independent second review is claimed."),
("How the current system works", 0,
"Take the bolt question. Before anyone asks it, I’ve already split the standards into passages and saved the edition and page for each one. When the question comes in, my system checks the edition, ranks the passages and screens the top five. DeepSeek writes from the passages that pass. My program then checks the citations. The newer version also checks quantities. The reader can open the page and verify the wording. The system passed 249 automated tests and 21 browser checks.",
"还用拧螺栓这道题举例。在读者提问之前，我已经把标准拆成一段段文字，给每段记下版本和原页。提问时，系统先核对版本，再给段落排序，筛选前五段。DeepSeek 根据通过筛选的段落写答案。系统随后检查引用，新版还会核对量值。读者能点开原页逐字确认。程序通过了 249 项自动化测试和 21 项浏览器检查。",
"被问到系统怎么跑时，按左、中、右三列讲。问到追问时补充，若上文有两本标准，“该标准”指向不清，系统会先请读者选一本。程序测试通过和整题答对要分开说。",
"OCS QA 0.2.0, documents.py, dialogue.py, retrieval.py, grounding.py and quantities.py. December interface. Proposal O1–O2. Local checks in software.json and browser.json."),
("Hybrid weights and the 48 extra queries", 0,
"A keyword score and a similarity score use different scales. I first rescale each one to the same range. A weight of one half gives them equal influence in the formula. All three weights tied on the development set, so I followed the tie-break rule. For the effect of wording, compare the bottom two rows. The same twelve facts appear without identifiers. Switching to everyday language cut keyword hits from ten to two. Hybrid went from ten to nine.",
"关键词分数和语义相似度的尺度不同。我先把两种分数分别缩放到相同范围。权重取零点五，公式里两边就各占一半。三个候选权重在开发集上并列，我按预先定好的规则选了中间值。如果想看问法的影响，请看右侧最后两行。同样十二个事实，都不给编号和年份，只把专业问法换成日常说法，关键词命中从十道降到两道，混合检索从十道变成九道。",
"问选参看左图，问口语改写看右表。开发集先比 Recall@5，再比 MRR@5。四十八次提问只涉及十二个事实。去掉编号和年份也会扩大检索范围。",
"closing-v1 calibration.json and weight trials, Recall@5 then MRR@5. December rankings.csv, 12 facts across four question forms. The test set was not used to select weights."),
("What the Evidence Gate can filter", 0,
"The gate asks whether a passage is worth sending to the model. It passes if term coverage reaches twenty percent or if the raw cosine similarity reaches zero point five. BM25 only supplies the first signal. To isolate the gate, I kept the saved rankings fixed and applied the rule again. It kept twenty-eight of fifty passages on unanswerable questions. On the device question, all five passed. They looked relevant, but relevance alone couldn’t tell us which rule applied.",
"门控要判断的是，一段文字值不值得交给模型。词项覆盖率达到百分之二十，或者原始余弦相似度达到零点五，满足一个条件就放行。BM25 只有第一项。为了单看门控起了什么作用，我固定当时的候选顺序，再筛一遍。不可答题的五十个候选段次留下了二十八个。可是在那道装置题里，五段全过了。文字相关，还不足以判断哪条规定适用。",
"问四次调用如何省下来时，说明 072–075 各去掉五段，076 去掉两段还剩三段。固定候选重放只做筛选，没有重新生成答案。",
"closing-v1 calibration.json, 12 threshold pairs. Fixed-list replay, item_checks.json, B3 and A2. The saved rankings differed on tests 006 and 069. No new answers were generated."),
("First attempts and provisional scores", 0,
"All four hundred first attempts count. If two runs of the same question produced the same answer, claims and status, I also checked that the evidence matched in content and order. Only then could they share a grade. Two hundred and forty grades each cover one attempt. Another fifty-six cover the remaining one hundred and sixty. That’s why I have two hundred and ninety-six records to review. I’ll keep the original scores and report any disagreements.",
"四百次首次运行都算在内。同一道题跑两次，即使回答、主张和状态都一样，我还要核对证据的内容、位置和顺序。全部一致，才能共用一次评分。二百四十条评分各对应一次运行，另有五十六条覆盖剩下的一百六十次。这样就有二百九十六条记录需要我复核。我会保留初评，并报告每一处分歧。",
"若问 B3 的三个数字，61/64 看检索命中，57/64 看整题初评正确，140/141 看有引用的主张得到支持。9 次首次引用失败照计，重试另存。本人看过原结果，复核属于事后自查。",
"measured_results.json, configurations. grading_audit.json, 296 masked records. Frozen snapshot with ordered document, location and text comparisons. 534 claims checked in the record mapping. Nine retries excluded."),
("Flash and Pro on the same inputs", 0,
"The main experiment used Flash. To see what changed with a different model, I later gave Flash and Pro the same seventy inputs each. For the sixty-four answerable questions, Pro matched the target quotation in six more cases. The median time was about one and a quarter seconds for Flash and two seconds for Pro. A model can quote the right page and still apply the wrong rule, as we saw with the two devices. I can’t conclude that Pro was more accurate.",
"主实验用的是 Flash。后来为了单看换模型会怎样，我把同样的七十份输入分别交给 Flash 和 Pro。在六十四道可答题里，Pro 多命中了六次目标引文。Flash 生成耗时的中位数是 1.24 秒，Pro 是 2.01 秒。前面两台装置的例子已经说明，引用的页码对了，规则照样可能用错。所以我还不能说 Pro 答得更准。",
"问为什么界面显示 Pro 时用这页。左图分母是 64 道可答题，右图是每个模型各 70 次的耗时中位数。12 月的 140 次回放单列，未替换 11 月主实验。",
"December paired_result.json, Flash and V4 Pro. Quotation match denominator 64. Generation latency in seconds. Separate from the November experiment.")
]
PLAN = [r[1] for r in ROWS[:8]]
assert len(ROWS) == 13 and sum(PLAN) == 275
assert all('|' not in v and '\n' not in v for row in ROWS for v in row if isinstance(v,str))


BREAKS = [
    ["If it cites"],
    ["My system sends", "The green answer"],
    ["But look at the sign.", "In a separate December replay"],
    ["I used twenty questions", "I compared three", "The same AI assistant"],
    ["With a known", "On twelve everyday"],
    ["I then tested", "This shows better"],
    ["Yet both", "The answer added"],
    ["By week twenty", "Identical results"],
    ["When the question", "DeepSeek writes", "The system passed"],
    ["All three", "For the effect"],
    ["It passes", "To isolate", "On the device"],
    ["Two hundred", "That’s why"],
    ["For the sixty-four", "A model can"],
]


def spoken_parts(number):
    """Keep rehearsal pauses at thought boundaries, independently of line wrapping."""
    text=ROWS[number-1][2]
    anchors=BREAKS[number-1]
    starts=[0]+[text.index(word) for word in anchors]+[len(text)]
    parts=[text[a:z].strip() for a,z in zip(starts,starts[1:])]
    assert all(parts) and ' '.join(parts)==text
    return parts


def script():
    sections = ["# 中期答辩逐页双语讲稿",
        "第 1–8 页只讲英文，目标 4 分 35 秒，留 25 秒机动。中文帮助理解，指图提示不用念。第 8 页结束后，第 9–13 页按提问选用，可直接用中文回答。"]
    t = 0
    for i,(title,sec,en,zh,cue,source) in enumerate(ROWS,1):
        span = f"{t//60}:{t%60:02} 起，{sec} 秒" if sec else "仅供问答"
        sections.extend([f"## 第 {i} 页　{title}（{span}）", *spoken_parts(i), zh, "**现场提示**　"+cue, "**核对依据**　"+source])
        t += sec
    return "\n\n".join(sections)+"\n"
