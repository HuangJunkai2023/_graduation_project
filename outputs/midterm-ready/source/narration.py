"""Keep the two existing routes and match each cue to its source slide."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]/'midterm-v2'
rows=json.loads((BASE/'source/talk.json').read_text(encoding='utf8'))
# Chinese full route, memory cues, and evidence for follow-up questions.
content = """各位老师好，我是黄俊凯，指导老师是黄德青教授。我的课题是基于大模型的接触网领域智能问答系统研究。想先请大家判断一个问题。如果模型引用的标准和页码都对，答案就一定可信吗？|标准对，页码对，答案呢？|看评委，问完停顿。|1|Proposal §1, research aim
我先从一道试验题说起，再沿着这个问题看系统怎么运行，最后汇报三组对照结果和中期以后的安排。|例子，系统，对照，下一步|顺着四个标题点一次。|13|Proposal §1, RQ1–RQ3
先请大家留意，题目问的到底是哪个量。|哪个量|直接翻到下一页。|22|November test 041
接触网给列车供电。查阅零部件试验标准时，读者常常需要核对具体要求。比如按这份二〇二〇版标准做紧固力矩试验，扭矩测试仪需要多精确？这里有个容易忽略的词，测试仪。系统服务于文档学习和查询，工程审批不在本项目范围内。|试验，仪器，年份|先指接触网，再指 Torque instrument。|1|Test 041, TB/T 2074-2020. Photograph by AlexHe34, CC BY-SA 3.0. https://commons.wikimedia.org/wiki/File:Overhead-lines-railway.JPG
这是十一月同一道题的两次回答。左边用向量检索，找到了装配时允许的力矩偏差，单位是牛米。右边混合检索找到了第五点六点二条，测试仪精度应优于正负百分之三。两条引用都能翻到文件第十页，却只有右边回答了刚才的问题。由此可以把找到条文、引文支持和答对整题分开检查。|牛米与百分数，同页不同量|先指两个单位，再指页码和条款号。|6|Frozen Flash, B2 and B3, test 041. TB/T 2074-2020, PDF p. 10, §5.6.2
已有铁路规范问答研究让工程人员参与出题，牵引供电的综述也讨论了版本问题。本课题针对中文接触网标准，分别检查哪种检索找到的条款更多，年份有没有用对，以及证据不足时能不能及时停下来。|检索，版次，停止|指右列三个研究问题，文献细节留待追问。|25|Reading guide [7], [9]–[11], [14], [16], [17]. [10] abstract only. [11] arXiv preprint
回到这道题，看看证据怎样从原文件进入回答。|跟着证据走|沿下一页上下两行讲。|3|Proposal O2
系统采用检索增强生成。二十五份标准文档切成三千三百四十一个片段，都保留原文位置。提问后，程序先限定标准和年份。关键词检索看原词，向量检索看语义。混合检索把两路分数分别归一化，再各取一半相加。排在前五的片段还要经过证据门控，符合条件且获准发送的内容才能交给模型。最后，程序检查引文和部分量值。|先选版，再排序，生成前筛选，生成后核对|沿流程从左到右，停在门控和引用校验。|5|ocs_qa/pipeline.py, retrieval.py, grounding.py, reader.py. Calibration w = 0.50
这里是十二月的两条本机回放。上面的试验定义可以带着引文展示。下面又是仪器精度题。原页是正负号，文件的文字层却把它读成了汉字“士”。模型给出了正负号，新的量值检查无法从引文确认这个符号，于是暂缓展示。这解释了为什么同一道题在十一月能得分，在新版界面却会被拦住。|十一月看原页判分，十二月程序查文字|从 003 指到 041，比较左下两个字符。|22|12 December, Pro replay 003 and 041. TB/T 2074-2020, PDF pp. 6 and 10
刚才的例子能解释一次错误。要比较方法，还需要让各组面对相同的问题。|同题对照|翻到实验设计。|10|Proposal O3–O4
一百道题按关联事实和对话分组，二十道用于选参数，八十道用于测试。测试里六十四道能答，十六道应该拒答或澄清。前三组只换检索方式。另两组以混合检索为基础，分别关闭年份检查和证据门控。十一月提前完成了四百次首次记录，九次引文失败保留在内。制题和评分由同一套人工智能助手流程完成，独立人工复核尚未完成。|二十选参，八十测试，五组，评分来源|指 20 和 80，再指 B3 与两个开关。|24|12 November, freeze closing-v1. PROTOCOL_ADJUSTMENT.md. 296 distinct scoring tuples for 400 first attempts
看检索结果。这里六十四道题都已经限定到一份标准，五十二道直接写明，十二道从上文继承。指定段落排进前五就算命中。关键词命中六十二题，向量四十九题，混合六十一题。混合比向量多十二题，比关键词少一题。右边看整题正确，混合是五十七题。所以在这批标准内定位的任务中，简单的关键词基线值得保留。再把两列放到一起看，五十六题既命中又答对。另有一道题虽然漏了指定段落，却从其他两页找到了足够的证据。|限定单份标准，六十二、四十九、六十一|先说明范围，再指检索列和右侧整题列。|26|B1, B2, B3 first attempts. 64 answerable items from five PDFs. 52 explicit and 12 inherited scopes
再看两个开关。左边，两组错版都是零，因为原库同系列只有一个年份，没法观察两版竞争。补充检查选了八对条款，各问两个年份。段落都带编号和年份时，打开过滤让首位选对的次数从十三次增加到十六次。这里只测了检索。右边，门控筛掉二十二段，四道题提前停止，但两组仍各有一次无依据回答。第五十题把另一种装置的要求也写了进来，那一题的五段材料都通过了门控。十二月还用同一条引文做了六个小测试。换掉数字，程序能发现。把“大于等于”改成“大于”，程序却会放行。|零错版的限制，十三到十六，筛掉二十二段仍错|先指左侧两种分母，转到右侧解释 050。|27|B3 vs A1 and A2. Paired clause check, identifier prefix. Week 15 evidence E15-06 and E15-07
接下来把给模型的证据固定，单独看看换模型的影响。|固定输入|稍停，说明这是补充检查。|19|December paired input lock
十二月把七十份相同的输入分别交给两个模型。在六十四道可答题上，检查展示的引文是否与目标文字重合。五十题两边都重合，绿色的六题只有 Pro 重合，还有八题两边都没达到条件。Pro 的请求中位耗时也更长。这能说明引文匹配的变化，至于每个条件有没有答全，还需要逐题判分。|同样的输入，五十加六，八道漏项|先指绿色六格，再指 1.24 秒和 2.01 秒。|21|12 December, paired_result.json. Same file and location plus eight consecutive matching non-space characters
系统已经能从提问走到原文核对。比如前面提过两份标准，再问“该标准”，以前程序会自己选一本，现在会让读者先选。演示版还补了年份写法和冲突追问的检查。接下来优先请获准的读者核查二十道样题，保留分歧，再用两版条文检查完整回答。原实验和后来的改动分别记录，最后整理报告和演示。|已完成，已改进，待复核|指澄清选项，沿下方三个节点说明进度。|18|Test 079, demo regression record, sample_design.json. Proposal milestones M3–M7
回到开头，页码正确只是第一步。读者还需要核对原文规定了哪个对象，适用哪些条件。这也是这个系统保留原文入口的原因。谢谢各位老师，欢迎提问。|对象与条件|停在此页，按问题选备份页。|4|Proposal O2. Cases 041 and 050
混合组五项点估计均达到开题设定的目标。请看引文支持率，它按一百四十一条陈述计数。整题正确率按六十四道可答题计数，答漏条件也会失分。|陈述和问题有不同分母|先讲目标，再讲分母与局限。|12|Proposal §1 planning targets. B3 first attempts
三个候选权重在开发集的召回和倒数排名上全部并列，所以按预先设定的规则取零点五。以第四十一题为例，精度段两个归一化分数是一和零点七四六，平均得到零点八七三，刚好超过装配段的零点八五九。门控另看词项覆盖率或原始余弦，两者满足一项就保留。|融合看归一化，门控看原始分|写出两段分数的平均值，提醒未用测试题调参。|11|Selection evidence, B3 test 041. Rounding shown to three decimal places
只有 Pro 命中的六题中，四次是 Flash 量值不匹配，两次是引文失败。两边都漏掉的八题，三题根本没有目标段。事后修复空格后，每个模型多展示三条，但目标重合各只增加两题。|漏项可发生在不同阶段|分开讲检索缺失和展示拦截。|23|Matched generation replay and post hoc spacing audit
四百次首次记录中的相同答案与证据组合去重后有二百九十六条，隐藏配置名称后评分，再映射回原记录。遮蔽减少了配置标签的影响，但制题和评分仍使用同一助手，不能排除共同偏差。|去重与遮蔽，仍有共同偏差|指出复算、复核和独立意见的区别。|24|PROTOCOL_ADJUSTMENT.md. Scoring archive, grades.jsonl. Reading guide [1]–[17]
横着看，找到指定证据的六十一题里，五十六题完整正确，五题未答全或出错。竖着看，第八题没有命中指定段，但从第八页和第十四页找到了替代证据，所以一共五十七题正确。今后可在测试前标记多组充分证据。|五十六加五，五十六加一|分别指矩阵第一行、第一列。|26|B3 cross-tabulation and items 008, 050. TB/T 2074-2020, PDF pp. 6, 8 and 14""".splitlines()
assert len(content)==len(rows)==22
for r,line in zip(rows,content):
    zh,key,cue,q,src=line.split('|')
    r.update(zh=zh,key=key,cue=cue,qa=int(q),source=src)
def change(n,**kw):rows[n-1].update(kw)
change(2,en="I will trace one mistake through the system, compare the results and explain what still needs checking.")
change(6,en="Railway engineers have contributed questions for a specification study. A traction power review also highlights changes of edition. My project tests how well the system locates a clause, respects the year and stops when it lacks evidence.")
change(9,title="When to show an answer and when to pause")
change(11,title="What changed in each comparison?",short_zh="二十五份标准文档切成三千三百四十一个片段。二十道题选参数，八十道题做测试。三组比较检索，另两组分别关掉年份检查和门控。四百次首次记录包括九次引文失败。制题和评分由同一套助手流程完成，独立复核还没完成。测试里六十四题可以回答，十六题应该拒答或澄清。")
change(12,title="Retrieval within a specified standard",short_zh="六十四道可答题都限定了标准和年份。关键词命中六十二，向量四十九，混合六十一。混合比向量多十二题，比关键词少一题，完整答对五十七题。五十六题既命中又答对，另有一题靠其他页的证据答对。这些结果只说明指定标准内的查找表现。",en="All sixty four answerable questions narrow the search to one document. Fifty two name the standard and twelve inherit it. BM25 found the target in the top five on sixty two questions. Dense found forty nine and Hybrid sixty one. Hybrid gained thirteen and lost one against Dense. BM25 remained competitive. On the right, Hybrid answered fifty seven questions completely. A retrieval hit by itself cannot guarantee a correct answer.",short_en="Each question specifies a standard directly or through context. BM25 found sixty two targets out of sixty four, Dense forty nine and Hybrid sixty one. Hybrid answered fifty seven questions completely. These figures describe passage search within a specified standard.")
change(13,short_zh="正式库每个系列只有一版，两组都没有错版。另选八对条款，各问新旧版。十六次检索，关闭年份过滤选对十三次，开启后首位全部选对。门控筛掉了二十二段，两组仍在第五十题混淆了两种装置。这说明主题相关的段落里，也可能有针对别的设备的要求。")
change(15,short_zh="十二月固定七十份输入，分别交给两个模型。在六十四道可答题中，Flash 有五十题的展示引文与目标重合，Pro 多了六题，请求中位耗时也更长。这里仅比较引文重合，整题正确还要另行检查。")
change(16,short_zh="提过两份标准后再问“该标准”，现在系统会先请用户选择。演示版也补了版次歧义的检查。下一步计划请有权限的读者独立复核二十道样题，再检验两版条文下的完整回答。原始实验成绩保留。")
change(19,title="How the system ranks and filters passages",en="All three weights tied on development recall and reciprocal rank. The planned tie rule selected one half. For item forty one, the two passages scored zero point eight seven three and zero point eight five nine after fusion. The gate then checks coverage or raw cosine.")
for r in rows:
    if r['page'] in (3,7,10,14):
        r['title']={3:'A question about accuracy',7:'How the system works',10:'What the tests showed',14:'Progress and next steps'}[r['page']]
    for prop in ('en','short_en'):
        for old,new in [
            ('when I tested that question','in a test of that question'),
            ('I compared configurations','the study compared configurations'),
            ('I compared three retrieval methods. I then switched off','The study compared three retrieval methods and then switched off'),
            ('Twenty development questions selected weights and thresholds.', 'Twenty development questions guided the choice of weights and thresholds.'),
            ('I indexed twenty five documents, tuned on twenty questions and tested on eighty.', 'The study used twenty five documents, twenty development questions and eighty test questions.'),
            ('I tested eight topics across two editions separately.', 'A separate test covered eight topics across two editions.'),
            ('I separately tested eight topics in two editions.', 'A separate test covered eight topics in two editions.'),
            ('Next I kept the evidence fixed and changed the model.', 'The next comparison kept the evidence fixed and changed the model.'),
            ('In December I replayed', 'The December study replayed'),
            ('I replayed seventy inputs', 'The study replayed seventy inputs'),
            ('I keep the December replay separate. I have prepared twenty cases for a second reader.', 'The December replay is separate. Twenty cases are ready for a second reader.'),
            ('I also repaired spacing in decimals and units and kept that later replay separate.', 'A separate check covered missing spaces in decimals and units.'),
            ('missing spaces in decimals','unwanted spaces in decimals')
        ]: r[prop]=r[prop].replace(old,new)
(HERE/'talk.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
