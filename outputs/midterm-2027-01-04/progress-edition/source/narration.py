from facts import *
from copy import deepcopy
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('explained',O/'讲解版/build.py')
old=module_from_spec(spec)
spec.loader.exec_module(old)

def narratives():
    previous=old.content(True)
    p=lambda n:previous[n-1]['pairs']
    ref=lambda n:previous[n-1]['source']
    corpus="Proposal O1. Research corpus manifest and candidate inventory, 12 Nov 2026. Local library tab, demo snapshot. TB/T 2074-2020, cover and clause 3.4."
    refs=[ref(1),"Proposal O1–O5. Corpus manifest, closing-v1, grading audit and December Flash report and visual draft.",corpus,
          "OCS QA, preprocessing.py, retrieval.py, grounding.py and quantities.py. Frozen settings, closing-v1 calibration.",
          ref(2),ref(3),"November closing-v1 measured_results.json. B1, B2, B3, A1 and A2. editions.csv and item_checks.json. Top five before screening.",ref(8)]
    rows=talk()
    for r,ref1 in zip(rows,refs):r['source']=ref1
    def backup(title,cue,source,pairs):
        rows.append(dict(i=len(rows)+1,title=title,cue=cue,source=source,sec=0,pairs=pairs))
    backup("How the current system works",previous[8]['cue'],ref(9),p(9))
    backup("Which documents entered the study?","区分原文件、标准编号和章节。主库缺正式版本对是本次研究的限制。",corpus,[
        ("Twenty-five is the size of this study. The application can accept more documents. I kept the original experiment separate so that adding a file later cannot change the original results.","二十五份是这次研究选取的规模。应用可以再导入资料，演示库和原实验分开保存，后续添加文件不会改变原实验。"),
        ("Fourteen files each supplied one standard. The fifteenth was a collection. Eleven parts had separate identifiers and covers. I recorded their original page ranges, so each citation can lead back to its source.","十四个原文件各对应一份标准。第十五个文件是合订本，其中十一份分部分标准各有编号和封面。我还保留了它们在合订本里的原页码范围，方便追溯。"),
        ("I found 27 eligible editions and kept two in reserve. The main library lacks two complete editions of the same standard. I therefore tested competing editions separately using excerpts.","符合当前筛选规则的有二十七份，其中两份备用。主库没凑齐同一标准的两个完整版本，所以我另外用两版的节选测试了版本选择。")])
    backup("How Hybrid combines the two scores","先解释两个分数分别缩放，按未舍入值计算。附加的十二个事实各有四种问法。",ref(10),p(10))
    backup("Five ways to answer the same questions","指蓝色 B3 和两个橙格。A1 只限系列，A2 仍保留提示词、引文检查和异常处理。",ref(4),p(4)[1:6]+[
        ("I kept the same model, instructions and citation checks. If the first attempt failed, it still counted. I saved retries separately.","模型、提示词和引用检查保持一致。第一次运行失败也计入结果，重试单独保存。")])
    backup("What changes when I check the year?",previous[5]['cue'],ref(6),p(6))
    backup("What can the Evidence Gate catch?","先解释两个条件满足任意一个就放行。再指绿色和红色的 600 mm，指出两个装置不同。",ref(7)+" "+ref(11),p(11)[:2]+[('The gate saved four calls. But both settings still produced one unsupported answer. Look at the two devices on the right.','门控节省四次调用，可两组都还有一条无依据回答。请看右边两台装置。')]+p(7)[3:])
    backup("First attempts and provisional scores","先解释 B3 的 61/64、57/64 和 140/141，分别衡量找到原文、整题正确和有引用的说法得到支持。",ref(12),p(12))
    backup("Flash alone and the full system",previous[13]['cue'],ref(14),p(14))
    backup("What could bias the results?","保留原始评分，明确同一助手初评与本人事后复核的局限。暂缓展示是后续检查，不能回写首次结果。",ref(12)+" Display-population.csv, stored November B3 replies.",[
        ("I hid the group names, but the same AI assistant prepared the questions and judged the answers. It may favour familiar wording. I cannot claim an independent assessment.","我隐藏了配置名称，但同一个 AI 助手参与出题和评分，仍可能偏向熟悉的措辞。初评没有独立性保证。"),
        *p(12)[2:3],
        ("Of 296 grades, 240 cover one attempt each, and 56 cover the other 160 attempts. I plan to review the original sources and record every disagreement. I have seen the scores, so this will be a retrospective check by one person.","二百九十六条评分里，二百四十条各对应一次，另五十六条覆盖剩余一百六十次。我计划对照原文并记录每处分歧。由于我看过结果，这属于本人事后复核。"),
        ("There is a separate risk when the app checks symbols. I ran the newer checks on 64 saved replies. Twelve triggered a warning, including nine that initially counted as correct. These warnings do not change the original scores.","另一个风险是展示时误拦。我对六十四条保存的回复使用后来的检查规则，十二条触发警告，其中九条原本初评正确。这个检查没有改写主实验。")])
    assert len(rows)==17
    more=deepcopy(rows)
    def expand(n,pairs,cue):
        more[n-1].update(pairs=pairs,cue=cue)
    expand(1,[
        ("Good morning. I’m Junkai Huang. I’ve built a system that helps people look up requirements in railway overhead line standards. I’ll start with what works today, show you the application and explain what I found when I tested it.","各位老师好，我是黄俊凯。我的系统帮助读者查接触网标准里的具体要求。今天先汇报已经完成的工作，再通过软件画面演示，最后讲测试中发现的问题。")],"不展开背景。先让老师知道随后能看到实际系统。")
    expand(2,[
        ("This table compares the plan with the work I can show you today. Start with the first two rows. I’ve built the library and connected it to the application. A reader can ask a question and open the exact page I used as evidence.","这张表把开题计划和目前能展示的成果放在了一起。先看前两行，我已经建好了资料库，也把它接进了应用。用户可以提问，还可以从回答直接查到原文。"),
        ("The next two rows show the testing work. I prepared a set of one hundred questions with AI assistance. Twenty helped me choose the settings. The other eighty went through five versions of the same program, giving four hundred first attempts.","接下来两行讲测试。在 AI 助手协助下准备了一百道题，二十道用来选参数，另外八十道分别用五种设置跑一遍，一共四百次首次运行。"),
        ("The tests have run, but I still need to check the questions and grades myself. Each standard in the main library also has only one searchable edition. That limits what I can say about choosing between two years.","程序已经跑完，题目和评分仍然需要我亲自复核。另外主库里每份标准只有一个版本能查，所以还不能充分评价多个年份同时存在时的效果。"),
        ("The last row covers the report and demonstration recording. I have drafts of both. I’ll update them after the review. Let’s look at the library first.","最后一行是报告和演示录屏，目前都有初稿。复核之后还要更新。下面先看资料库。")],rows[1]['cue'])
    expand(3,[("I first screened 1,051 PDF and Word files. The number on the first line counts files, including duplicates and material that did not qualify. The search produced 138 candidates, including individually numbered parts from a collection.","第一行的一千零五十一指筛查过的文件数，里面还有重复文件和不符合条件的材料。初筛整理出一百三十八个候选条目，其中包括从合订本中拆出的独立编号标准。"),
        ("I excluded drafts and files that gave me too little readable text. That left twenty-seven eligible editions. I selected twenty-five, within the range in my proposal, and kept two in reserve.","排除草稿和提取不出足够正文的文件等情况后，有二十七份符合筛选规则。我按开题计划选了二十五份，留下两份备用。"),
        ("On the right you can see the import screen. More documents can go into the application later. For a fair comparison, I kept the test library fixed.","右边是实际的资料导入界面。以后还可以添加新资料。为了让各组比较公平，这次用的实验库保持固定。"),
        ("Look at the short passage below it. A reader needs this one definition, not a whole book. I divided the library into 3,341 passages and stored a vector for each one so the program could search by meaning. The page and edition stay with each passage.","请看下方的一小段原文。用户可能只需要查这一个定义。我把资料拆成三千三百四十一段，给每一段存了一个向量，用于按意思检索。每段还带着原页码和版本信息。")],rows[2]['cue'])
    expand(4,[rows[3]['pairs'][0],*p(5)[1:5],("For Hybrid, I put the keyword score and meaning score on a common scale from zero to one. I then average them for each passage. That gives me a single list to search through.","混合检索会把关键词分数和语义分数各自缩放到零到一，再求平均，这样每段只有一个综合分，按这个分数排队。"),rows[3]['pairs'][-1],("I’ll show you what a reader sees, using a question from the same standard.","下面我用同一份标准里的另一道题，展示读者实际看到的画面。")],"先看左边处理顺序，再指右边三行。Dense 比较向量方向的计算叫余弦相似度。")
    expand(5,p(2)[:4]+[("Both instructions appear in the original text. That makes this answer easy to verify. But what if the program finds the right page and reads a symbol incorrectly?","两点要求都能在原文里核实。那如果程序找对了原文，偏偏把一个符号认错了呢？")],rows[4]['cue'])
    expand(6,p(3)[:4]+[("A warning tells the reader to inspect the PDF. It can't tell us which side is wrong. To measure the rest of the system, I also tested how it finds passages before writing an answer.","警告的作用是请读者查看原件。它无法单独判断究竟哪一边错了。除了回答后的核对，我还测试了回答前的原文检索。")],rows[5]['cue'])
    expand(7,[p(4)[1],p(4)[6],(p(5)[7][0].replace("the charts","the chart"),p(5)[7][1]),("That chart measures search. It tells us whether the answer was within reach. I still had to check whether the model actually used the right part of the text.","这张图只看检索。能找到只说明有机会答对，还要检查模型实际有没有用对。"),rows[6]['pairs'][-1],("These are two different groups of four questions. The year check catches missing editions. The gate stops requests with no relevant evidence. Both gate settings still produced one unsupported answer in eighty attempts.","这两次提到的四道题是不同的。年份检查拦下的是缺版请求，门控拦下的是一段相关证据都没有的请求。开关门控两组各有一次回答缺少依据。")],rows[6]['cue'])
    expand(8,[p(8)[2],p(8)[3],("In week twenty-one, I’ll update the report and record the narration. By week twenty-four, I’ll check the final files and test the system again. This tool helps people study standards. It cannot authorise a railway operation. Thank you. I welcome your questions.","第二十一周修改报告并录制解说，第二十四周核对提交文件，再测试系统。工具用于学习和查阅标准，不承担铁路运营决策。谢谢各位老师，欢迎提问。")],rows[7]['cue'])
    for i,entry in enumerate(rows[:8]):
        start=sum(r['sec'] for r in rows[:i])
        clock=lambda n:f'{n//60}:{n%60:02d}'
        entry['cue']=f"{clock(start)}–{clock(start+entry['sec'])}　"+entry['cue']
    return rows,more
