"""One bilingual script drives the notes, handout and rehearsal timings."""
TITLE="A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field"
CARDS=[]


def page(title,seconds,en,cn,cite="",src=None,template=None,edits=None):
    card=dict(title=title,seconds=seconds,en=en,cn=cn,cite=cite,source=src or cite.rstrip(".。"),edits=edits or {})
    if template:
        card["template"]=template
    CARDS.append(card)


page(TITLE,16,
     "Good morning. I am Junkai Huang. My project asks a practical question about overhead contact system standards. If a search finds the right page, can the reader trust the answer?",
     "各位老师好，我是黄俊凯。我的项目研究接触网标准问答。我想从一个很实际的问题开始。系统已经找到正确的那一页，读者就可以相信答案了吗？",
     src="Signed project title and proposal, p. 1",template=1)
page("Contents",10,
     "I will show a failure, explain how I measured it, and discuss which safeguards helped and where they fell short.",
     "我先讲一个真实的失败案例，再讲如何做对照实验，最后说明哪些保护措施有作用，哪些地方仍然会出错。",
     src="Project report, Sections II–V",template=2)
page("System and scope",5,
     "First, consider two requirements on the same page.",
     "第一部分，先看同一页里的两条要求。",
     src="TB/T 2180–2018, file p. 8",template=3,
     edits={"Standards consultation":"Two devices on one page","Evidence and edition labels":"One ambiguous follow-up","Local working system":"Source inspection"})
page("The same number can describe two devices",30,
     "Question fifty asks about the wire shifting device. The specified minimum is six hundred millimetres on each side. A nearby clause for a lifting and shifting device uses a strict inequality. The Hybrid answer included both statements. The extra one changes what happens exactly at the boundary. Checking the number and the page alone would miss this error.",
     "第 050 题问导线拨线装置。左右两侧的下限均包含 600 毫米。同一页还有抬拨线装置，另一条款要求严格大于这个数。Hybrid 的回答把两条都写进去了。恰好等于边界时，两个判定不同。若只检查页码和数字，就会放过错误。",
     "Test 050 · TB/T 2180–2018 · PDF file p. 8 · §§4.10.5 and 4.10.11.2",
     "Test 050, B3. TB/T 2180–2018, file p. 8. Context photo by AlexHe34, Wikimedia Commons, CC BY-SA 3.0")
page("The reader can resolve an ambiguous follow-up",29,
     "This is the working Streamlit interface. After two standards have been mentioned, the user asks for the minimum length in that standard. There are two possible meanings. The system asks which standard the user means. Even after the reader chooses one, no usable passage survives in this example. Clarifying the request and finding sufficient evidence are separate steps.",
     "这是实际运行的 Streamlit 界面。前面谈到两份标准，接着问“那该标准的最小长度呢”。这里的“该标准”指代不明，所以系统先让用户选择。即使选了其中一份，这个例子里仍然没有候选能通过门控。澄清问题和证据充足是两件事。",
     "Offline Chrome test · Context case 079 · Local BM25 · No generation request")
page("Study design",5,
     "I tested three decisions along this path.",
     "第二部分，我把这条流程拆成三个可以检验的决定。",
     src="Project report, Sections II–III",template=6)
page("Three decisions determine what reaches the reader",32,
     "The index holds twenty-five standards and 3,341 passages with vectors. First, the requested family and edition constrain the search. Second, BM25 matches terms, Dense compares vectors, and Hybrid combines their scores. Third, the gate screens the candidates. DeepSeek receives numbered evidence when permitted. The interface checks each quotation and opens the source page or Word paragraph for inspection.",
     "库里有 25 份标准，3,341 个文本块及对应向量。先限定标准系列和版本，再由 BM25 匹配词项、Dense 比较向量或 Hybrid 融合两种分数。Evidence Gate 最后筛候选。只有获得许可时才把带编号的证据交给 DeepSeek。系统检查引文，读者能打开原 PDF 页或 Word 段落继续核对。",
     "PDF / DOCX ingestion · SQLite · BAAI/bge-m3 · DeepSeek Flash in the frozen study")
page("Five configurations share the same 80 test questions",31,
     "Twenty development questions fixed the weight and thresholds. I kept eighty separate for testing. The first three configurations change the ranker. A1 retains family filtering and removes the edition checks. A2 bypasses the gate while retaining the prompt and citation checks. This gives four hundred first attempts. Nine citation failures remain in that total, even when a later retry succeeded.",
     "开发集用 20 题选权重和阈值，测试集另留 80 题。前三组换检索方法。A1 只关版本相关检查，仍限标准系列。A2 关门控，保留提示词和引文校验。共 400 个首次结果。其中 9 次引文失败仍保留，后来重试成功也不替换原结果。",
     "closing-v1 · A1 retains the family filter · A2 retains prompting, citation checks and error handling")
page("How 400 attempts map to 296 grading records",35,
     "A grade can be reused only for the same question, answer, claims, status and ordered evidence. Fifty-six repeated records cover a hundred and sixty attempts. The other two hundred and forty stand alone. The same software assistant prepared the questions and gave the preliminary grades with configuration names hidden. That can introduce shared bias. I therefore report answer quality as provisional, pending a separate student review.",
     "只有同一题的冻结信息、答案、主张、状态和有序证据都相同，才能共用一次评分。56 条重复记录对应 160 次，另 240 条各对应一次，因此是 296 条。制题和初评用了同一软件助手，虽然隐藏了配置名，仍可能存在共同偏差。涉及语义的分数都标为初评，等本人另行逐项复核。",
     "Grading audit · 100 source questions · 296 distinct output records · 534 claims",
     "grading_audit.json and PROTOCOL_ADJUSTMENT.md. The intended manual procedure has not been completed.")
page("Results and limitations",5,
     "The strongest result depends on how the question is asked.",
     "第三部分，最值得注意的是问法会影响检索表现。",
     src="Project report, Section IV",template=9,
     edits={"Measured comparisons":"Main test and new questions","Source-bound failure analysis":"Editions and evidence","Uncertainty and study limits":"Limits of the comparisons"})
page("RQ1   Hybrid beat Dense on the main test",33,
     "Recall at five asks whether a designated passage appeared among the first five candidates, before the gate. Hybrid found sixty-one of sixty-four targets. That is twelve more than Dense and one fewer than BM25. The paired intervals tell the same story. Every answerable question already identified the standard and year, sometimes through the dialogue. Exact wording had a strong starting point.",
     "Recall@5 看的是门控前五个候选里有没有指定证据。Hybrid 命中 61 道，比 Dense 多 12 道，比 BM25 少 1 道。配对区间也支持这个判断。64 道可答题都知道标准号和年版，有些来自上文。这给精确匹配创造了很有利的条件。",
     "64 answerable questions · 50 test groups · Paired bootstrap, 2,000 resamples · Seed 3801")
page("Removing identifiers changed the comparison",35,
     "I then tested twelve facts four ways, using technical or everyday wording, with or without an identifier. In the bottom row, BM25 found two targets, Dense eight and Hybrid nine. Across the forty-eight questions Hybrid had the most hits, but Dense placed hits slightly higher on average. The same facts recur in every row. This small diagnostic motivates a further study with real user questions.",
     "补充实验另选 12 个事实，每个事实有专业和口语两种问法，再分别带或不带标准号和年版。请看最后一行。不带编号的口语题里，三种方法分别命中 2、8、9 道。总命中量 Hybrid 领先，但 Dense 的平均倒数排名略高。四行反复使用同一组事实，后续还要用真实用户问题验证。",
     "26 Dec diagnostic · 12 purposively selected facts × 4 wordings · Retrieval only · No pooling with the main test")
page("RQ2   A missing edition can be detected earlier",33,
     "Both systems recorded zero wrong-edition answers in sixty-eight requests. Sixty-four editions were available and four were absent. With checking enabled, the four absent requests stopped before generation. Without the check, four extra model calls still produced no answer. No competing editions were indexed together. A separate clause lookup illustrates the value of year filtering but cannot establish a lower wrong-answer rate.",
     "有明确版本的 68 道题中，64 道能找到所需版本，4 道缺版。两组错版作答都是零。开启检查会让缺版题提前停止。关闭后多调了四次模型，最后仍没给出答案。主库没有两个正式版本同时竞争，所以另外的条款定位实验只能说明检索层面，不能证明错版回答率已经下降。",
     "B3 vs A1 · 64 present + 4 absent · Separate 16-case BM25 clause lookup, no generation")
page("RQ3   The gate saved four generation calls",34,
     "For unanswerable questions, fifty candidate occurrences entered the gate. Twenty-two were removed. Four questions lost every candidate and avoided generation. Yet both systems produced one unsupported answer in eighty and fourteen justified stops in sixteen. Three correctness decisions differed, but all three had matching reconstructed inputs. Model variation remains an alternative explanation. I cannot attribute those differences to the gate.",
     "不可答题共有 50 段次进入门控，去掉 22 段次，其中 4 题候选被全部清空，所以少调了 4 次生成。两组无依据作答都是 1/80，合理拒答或澄清都是 14/16。完整正确判定有三题不同，但这三题重建的模型输入相同，不能排除模型波动，因此不能把差异归因于门控。",
     "B3 vs A2 · Answerable candidates retained 320/320 · Unsupported answers and stops use provisional grades")
page("A length cannot answer a question about mass",32,
     "Here the passage is fixed. On the left the user asks how long a specimen should be. On the right the question asks how heavy it should be. The gate admitted both. The model repeated the length for the mass question. The earlier validator accepted it. A later display check now withholds it. This is a regression example because the case helped design the fix.",
     "这个对照把证据段固定下来。左边问试样多长，右边问试样多重。两题都通过了门控，右边的模型草稿却还是给了长度。补充实验当时的校验让它通过了。后来增加物理量检查，现在回放时会暂缓展示。这道题启发了修复，因此它只能算回归案例。",
     "G4S and G4I · TB/T 2809–2017, paragraph 198 · Two different questions · Replay of the same saved drafts")
page("Conclusions and discussion",5,
     "What should a reader take away from these findings?",
     "第四部分，回到使用者能从这些结果中得到什么。",
     src="Project report, Section V",template=12,
     edits={"Three research questions":"Engineering trade-offs","Scope and limitations":"Strength of the evidence","Delivered system and evidence":"Priorities for the next study"})
page("Stricter checks can also hide useful answers",32,
     "I replayed the newer checks on the sixty-four Hybrid responses to answerable questions. Twelve were held. Nine of those had previously received full credit. The separate Pro replay on the right illustrates a hold when an extracted symbol is uncertain. That is why the system explains the decision and keeps the source available. A hold alone is a poor measure of safety.",
     "把新检查用在 64 条可答题的 Hybrid 存档回答上，12 条会被拦下，其中 9 条原先被初评为完整正确。右图另用 Pro 的独立回放说明抽取符号不清时的拦截，不属于左边统计的样本。因此界面要说明为什么暂缓展示，并且能回到原页。单数拦截次数不足以评价安全性。",
     "Post-study replay · 64 archived B3 responses · Original manual verification remains outstanding")
page("What the current evidence supports",30,
     "The main contribution is a trace from a question to the exact passage and the decision to answer. BM25 is a reasonable local default for well-specified searches. Hybrid merits further tests on everyday language. Edition checks and the gate reduced avoidable calls in these cases. A stronger study needs competing full editions, new user questions and verification against the originals.",
     "主要成果是把提问、证据位置和回答决定连成可以核查的一条线。范围明确时，BM25 适合作为本地默认。口语表达值得进一步试 Hybrid。版本检查和门控在这些案例里都省下了调用。下一步需要真实双版本材料、独立的新问题和逐项原文核验。",
     "Current scope · Document study and consultation · No certification or operational decisions")
page("Questions and discussion",8,
     "Thank you. I would be happy to trace any of these cases back to its source.",
     "谢谢各位老师。欢迎提问，也可以指定一个案例，一起追溯到原始证据。",
     src="Viva discussion",template=15,
     edits={"Evidence-traceable OCS standards consultation":"Questions and discussion",
            "Frozen comparisons and recorded findings":"From the question to the source passage",
            "Questions and discussion":"Junkai Huang    |    201804121"})

page("First attempts and scoring denominators",0,
     "The rows have different units. Recall and correctness use the sixty-four answerable items. Claim support uses the displayed claims of that configuration. A verification failure is retained in the test and cannot earn refusal credit.",
     "各行统计单位不同。命中和正确性看 64 道可答题，引用支持按该组实际展示的主张计。校验失败仍留在首次结果中，不能得拒答分。",
     "closing-v1 · Numerators and denominators are taken from measured_results.json")
page("Parameter selection used development data only",0,
     "All three weights tied on Recall and reciprocal rank on sixteen answerable development questions. The planned tie rule selected one half. Gate selection used twelve threshold pairs and 152 provisional passage labels. Retrieval rank and the gate use different forms of the cosine score.",
     "开发集 16 道可答题上，三个权重在命中率和倒数排名上并列，所以按事先约定选择 0.50。门控比较 12 个阈值组合，依赖 152 个初始段落标签。检索融合用归一化分数，门控则用原始余弦。",
     "closing-v2 calibration · 20 development questions · No tuning on the 80 test questions")
page("Why hits and correct answers can disagree",0,
     "Fifty-six Hybrid responses were both hits and provisionally correct. Five further hits lost credit. Item eight missed the designated passage but cited two other locations that jointly covered the facts. Counting a hit and judging an answer are different operations.",
     "Hybrid 有 56 题既命中又初评正确，另有 5 题命中了但未获完整正确。第 008 题没有命中指定位置，却由另外两处合起来说明了必要事实，因此初评正确。检索命中与答案正确不能混成一项。",
     "B3 · Test 008 · TB/T 2074–2020 · File pp. 6, 8 and 14 · One reference location may be too narrow")
page("Two cases that change the interpretation",0,
     "A speed-only rule would add one correct item to every arm. That sensitivity check leaves the ordering unchanged. For item fifty-nine, all five first attempts failed citation validation. A later response had a short quote. The original discarded drafts cannot establish an identical cause.",
     "第 051 题若仅按速度范围来评，各组都加一题，排序不变。第 059 题在五组首次作答中都没通过引用校验。后来 Flash 中出现五个非空白字符的短引文，但原始失败草稿没有保留，不能由后来案例反推五次失败的具体原因。",
     "Sensitivity analysis only · 051 uses TB/T 2180–2018, file p. 9 · 059 compares November failures with December replay")
page("Four controlled pairs separate three decisions",0,
     "The rows share a fixed passage within each pair. The gate accepted all eight. For the insufficient half, two drafts were model refusals. Later display checks held the other two for a device or quantity mismatch. One model response was shared when the two rules admitted identical evidence.",
     "每一对共用一段。门控把 8 题全放行。4 个单段不足的情形中，2 个由模型拒答，另外 2 个由展示检查拦下。两个规则接收相同输入时共用一条草稿，因此没有 16 次独立生成。",
     "8 single-passage queries · 16 paired decisions · 8 model drafts · Assessment remains provisional")
page("Latency, access and reproducibility",0,
     "These are median values across all eighty first attempts per arm, including early stops. Stage medians need not sum to the total median. The verification routine checks the original source hashes and reruns the statistics offline with the matching code.",
     "这里是每组 80 个首次请求的中位数，提前停止也计算在内。各阶段的中位数不能直接相加得到总时延中位数。复算会核对原件指纹，并用各自当时的代码在断网条件下核验。",
     "Measured latency in ms · All first attempts · Controlled source and vector snapshots remain on the authorised machine")
page("Sources and further reading",0,
     "The project uses established retrieval and citation methods. The contribution lies in tracing the decisions in this particular standards task. The written report gives full references and the local evidence tables identify the corresponding tests.",
     "项目使用已有检索和引用方法。贡献在于对接触网标准问答的决策过程进行可核验的拆解。完整文献见英文报告，实验对应关系见本地数据表。",
     "Reference numbers match the final report review draft · The photo on slide 4 is credited on that slide")
