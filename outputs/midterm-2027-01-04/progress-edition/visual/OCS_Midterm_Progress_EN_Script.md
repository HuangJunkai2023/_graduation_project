# 中期答辩逐页双语讲稿

正式稿　 /　 4 分 45 秒

第 1–8 页是英文主讲，中文逐段对照。第 9 页起是备答，按现场问题选用。指图提示和出处不用念。

## 01　Midterm presentation

**英文主讲**　0:00–0:10　正面看评委。说完 what remains 后翻页。下午用 Good afternoon。

Good morning. I’m Junkai Huang. I’ll show you the system I built, how I tested it and what remains.

各位老师早上好，我是黄俊凯。接下来我会展示已经做出的系统、我怎样测试它，以及接下来还要完成的工作。

**出处**　Project title and objectives. ELEC3801 Project Proposal Form, pp. 1–2. SWJTU presentation template, cover.

## 02　What I have built so far

**英文主讲**　0:10–0:40　先指前两行的成品，然后沿着状态列往下看。讲到人工复核时停一下。

Readers can now ask a question in Chinese about railway overhead line standards and open the page behind the answer.

我做的是接触网标准问答系统。读者可以直接用中文提问，再点开回答所依据的原文页。

I’ve built the library, connected it to the application and run the planned tests. I still need to review the grades. The library has one edition of each standard. Let’s start with the library.

目前我已经建好资料库，打通了从提问到查看原文的整个流程，也跑完了计划中的对照实验。评分还需要我本人复核。库里每份标准目前也只有一个版本。先来看资料库是怎么建起来的。

**出处**　Proposal O1–O5. Corpus manifest, closing-v1, grading audit and December Flash report and visual draft.

## 03　From source files to searchable passages

**英文主讲**　0:40–1:10　先看左边筛选过程，再指右侧真实界面上的三个计数。15 个原文件中有一本合订本，入选的 11 个分部分标准有各自编号。

I screened over a thousand files, excluding duplicates, drafts and unreadable scans. I selected twenty-five standards for this experiment. Readers can add more later.

我从一千多份 PDF 和 Word 文件开始筛选。里面有重复文件、草稿，还有很难提取正文的扫描件。这次实验选了二十五份标准，以后还可以继续添加。

I split them into 3,341 passages. Each keeps its edition and source location so readers can check the original.

我把它们拆成了三千三百四十一段短文本。每一段都保留了版本和在原文件里的位置。这样用户看到回答以后，就能回到原文核实。

**出处**　Proposal O1. Research corpus manifest and candidate inventory, 12 Nov 2026. Local library tab, demo snapshot. TB/T 2074-2020, cover and clause 3.4.

## 04　How the system finds evidence

**英文主讲**　1:10–2:05　先顺着上方箭头读三个词，再指两处绿色的“螺栓”。右边箭头是示意。最后沿下方流程引出下一页。

How does the system find a useful passage? Suppose I ask, “How do I tighten the bolt?”

系统怎么找到有用的原文？假设我问，“螺栓怎么拧紧？”

After checking the edition, I use Jieba to split the Chinese question into three words. Look at the green word, “bolt”. BM25 finds it in the question and the clause.

核对版本后，程序用结巴把这句话分成“螺栓、怎么、拧紧”。看绿色的“螺栓”，BM25 在问题和条款里都找到了这个词。

The clause says “apply torque” where I said “tighten”. Dense search uses BGE-M3 to turn both texts into vectors. Similar directions suggest similar meanings.

我说的是“拧紧”，条款写的是“施加紧固力矩”。Dense 用 BGE-M3 把问题和段落变成向量，方向越接近，意思可能越相近。

Hybrid averages the two scaled scores. The Evidence Gate screens the top five passages. DeepSeek only answers if at least one passes. Let’s check the citation.

Hybrid 将两种分数归一化后取平均。证据门控再筛前五段，至少一段通过才请 DeepSeek 回答。下面我们去核对引用。

**出处**　OCS QA preprocessing.py, retrieval.py and pipeline.py. Illustrative query, real Jieba tokens. TB/T 2074-2020, clause 3.4, PDF p. 6. Vector directions are schematic.

## 05　A question, an answer and the original page

**英文主讲**　2:05–2:55　按编号指图，绿色区域是回答，来源 1 对应下方的原件。给评委几秒钟看“缓慢施加”和“破损”。截图来自 12 月 26 日 Flash 回放。

Here’s a real example. Look at the question above. During a bolt test, how should I apply the turning force, and what should I check afterwards?

这是系统一次实际运行的画面。请看上方的问题。做紧固力矩试验时，应该怎样给螺栓施加力矩，之后又要检查什么？

The system found five passages in the 2020 edition I requested. In green, the answer says to apply the force slowly and check the parts for damage.

我指定了二〇二〇年版。系统在这个版本中找到了五段。绿色区域是回答，提到要缓慢施加力矩，并检查零件有没有破损。

How can I check that? I open the citation. It takes me to page six of the PDF. At the bottom, you can see both instructions in clause three point four. I can now check the answer against the standard myself.

我怎么核对？点开引用就能找到 PDF 第六页。请看最下方的原文，刚才那两点都能在第 3.4 条里找到。这样读者就能自己对照标准核实回答。

**出处**　TB/T 2074-2020, clause 3.4, PDF p. 6 (printed p. 2). 26 Dec Flash replay, test-003. Corpus manifest and closing-v1 index. English wording summarises the Chinese text.

## 06　When the program misreads a symbol

**英文主讲**　2:55–3:30　先指原文和两个不同符号，再指右侧警告。新检查用于生成后的展示环节，与生成前的门控分开。十一月正确回答来自存档，右图是十二月单独回放。

Checking the original page helped me spot a problem. Look at the green sign. The PDF requires accuracy better than plus or minus three percent. My program copied that sign as the Chinese character in red.

核对原件时，我发现了一个问题。请看绿色的正负号。PDF 中写的是“精度优于正负百分之三”，程序提取文字时把正负号读成了红色的汉字“士”。

I added a warning when numbers, symbols or units don’t match. It even blocked a correct saved answer because the extracted text was wrong.

我加了一步检查，核对数值、符号和单位。对不上时，系统会提醒用户。可我拿以前保存的正确回答试了一遍，它也被拦住了。这次出错的是提取出来的文字。

**出处**　TB/T 2074-2020, clause 5.6.2, PDF p. 10. Archived B3 test-041 and display-population.csv. Later checks on 64 displayed replies flagged 7 symbol, 3 quantity, 1 range and 1 device issue. The Flash screenshot is from the separate 26 December E1 run, test-041.B3.1.

## 07　What the November tests showed

**英文主讲**　3:30–4:20　指顶行区分开发题和测试题，左图先解释命中，再报数字。右边两个四次指不同请求，不能相加。底部评分局限必须说明。

I used twenty questions to choose settings, then ran eighty other questions five ways. That gave four hundred first attempts.

我用二十道题选参数，然后用五种设置分别跑另外八十道题，一共记录四百次首次运行。

For sixty-four questions, the documents contained an answer. I counted how often the right passage appeared in the top five. BM25 found it sixty-two times, just once more than Hybrid. Dense found it forty-nine times.

其中六十四道题能在资料里找到答案。我统计了正确段落能否进入检索结果前五名。BM25 命中六十二次，只比 Hybrid 多一次，Dense 命中四十九次。

The year check stopped four requests for missing editions. Screening saved four model calls. The same AI assistant drafted the questions and graded the answers, so the grades are provisional.

年份检查提前拦下了四次资料库里没有指定版本的请求。证据筛选省了四次模型调用。同一个 AI 助手参与了出题和评分，所以回答的评分还只是初评。

**出处**　November closing-v1 measured_results.json. B1, B2, B3, A1 and A2. editions.csv and item_checks.json. Top five before screening.

## 08　What remains before submission

**英文主讲**　4:20–4:45　指 Week 20 两项复核任务。最后停在本页，按评委问题跳转到隐藏页。

I’ll check all one hundred questions against the originals and review the grades. Identical results on the same question share a grade, leaving 296 records to check.

下一步，我要对照原文复核一百道题，再核对评分。同一道题下完全相同的结果共用一条评分，所以我需要检查二百九十六条记录。

Then I’ll revise my report and video. Thank you. I welcome your questions.

复核以后，我会根据结果修改报告和视频，再完成提交。谢谢各位老师，欢迎提问。

**出处**　Proposal O3–O5, grading_audit.json and the single-student retrospective review plan. No completed personal scoring or independent second review is claimed.

## 09　How the current system works

**问答备用**　如果老师问“你自己做了什么，DeepSeek 又做了什么”，按左、中、右三列讲。最后再交代程序测试情况。

可以分成两件事。第一件是提前把资料整理好，第二件是用户提问时，程序从这些资料里找依据。等依据找到了，才轮到 DeepSeek 来写答案。

Think of two jobs. First, I prepare the library. Then, when someone asks a question, the program uses that library to find evidence. DeepSeek comes in after that search.

看左边。我把文件拆成了三千三百四十一段，给每一段记下版本和原文位置。我还准备了两种查找方式，一种根据词来找，另一种用一千零二十四个数字组成的向量来表示这段话的意思。

On the left, I split the files into 3,341 passages. I store the edition and source location with each one. I also prepare two ways to find it later, one using words and one using a list of 1,024 numbers that represents its meaning.

再看中间。假设用户追问“那这份标准里的下一个试验呢？”如果前面提过两份标准，现在分不清指哪份，程序会请用户先选清楚。能确定的话，就核对版本，继续找段落。

In the middle, suppose the reader asks, “What about the next test in that standard?” If the conversation mentions two standards and I can’t tell which one they mean, the program asks them to choose. Otherwise it checks the edition and searches for passages.

最后看右边。程序筛选排名前五的段落，让 DeepSeek 根据通过筛选的材料写答案。我的程序再去核对引用，新版还会检查量值。读者可以从界面打开原文。Flash 版在全新环境中通过了 252 项程序测试。这些测试检查程序是否按设计运行，问答准确率还要另外测。

On the right, the program screens the top five passages. DeepSeek writes from those that pass. My program checks the citations and, in the newer version, the quantities. The reader can then open the source in the interface. The Flash build passed 252 tests in a clean environment. These tests check how the program runs. They don’t tell us how often it gives the right answer.

**出处**　OCS QA 0.2.0, documents.py, dialogue.py, retrieval.py, grounding.py and quantities.py. December interface. Proposal O1–O2. Flash build recorded in reproduce/clean-install.json.

## 10　Which documents entered the study?

**问答备用**　区分原文件、标准编号和章节。主库缺正式版本对是本次研究的限制。

二十五份是这次研究选取的规模。应用可以再导入资料，演示库和原实验分开保存，后续添加文件不会改变原实验。

Twenty-five is the size of this study. The application can accept more documents. I kept the original experiment separate so that adding a file later cannot change the original results.

十四个原文件各对应一份标准。第十五个文件是合订本，其中十一份分部分标准各有编号和封面。我还保留了它们在合订本里的原页码范围，方便追溯。

Fourteen files each supplied one standard. The fifteenth was a collection. Eleven parts had separate identifiers and covers. I recorded their original page ranges, so each citation can lead back to its source.

符合当前筛选规则的有二十七份，其中两份备用。主库没凑齐同一标准的两个完整版本，所以我另外用两版的节选测试了版本选择。

I found 27 eligible editions and kept two in reserve. The main library lacks two complete editions of the same standard. I therefore tested competing editions separately using excerpts.

**出处**　Proposal O1. Research corpus manifest and candidate inventory, 12 Nov 2026. Local library tab, demo snapshot. TB/T 2074-2020, cover and clause 3.4.

## 11　How Hybrid combines the two scores

**问答备用**　先解释两个分数分别缩放，按未舍入值计算。附加的十二个事实各有四种问法。

可以把每个段落看成拿到了两门成绩。一门看关键词对不对得上，另一门看意思近不近。这两门原来的计分方式不同，所以我先把两组分数分别换算到零到一之间。

Let’s give each passage two marks. One measures the match between words. The other measures how close the meanings are. The two methods use different scales, so I first put each set of marks on a scale from zero to one.

看第一行。仪器精度这段的关键词得分最高，语义分也不低。第二行扭矩误差那段虽然语义分更高，但在关键词上落后得更多。两门各占一半，仪器精度就以 0.873 比 0.859 的微小优势排在前面。

Look at the first row. The accuracy passage has a perfect keyword score and a fairly high meaning score. The second passage wins on meaning, but it loses more points on words. With half the weight on each mark, the accuracy passage wins by a small margin, 0.873 to 0.859.

为什么各占一半？我试了三种设置，让语义分分别占四分之一、二分之一和四分之三。在开发题上，先看能不能找进前五，再看排位靠不靠前，三个权重都打平了。最后按事先定好的规则取中间值。

Why half? I tried giving the meaning score a quarter, a half and three quarters of the weight. On the development questions, all three tied on finding the passage and on how high it ranked. The rule I set in advance chose half.

再看右边最后两行。这次问的是同样十二个事实，两行都不写标准编号和年份。只把专业术语换成日常说法，关键词检索就从命中十道降到了两道，混合检索从十道降到了九道。这能帮我们看清措辞对这十二个例子的影响。

Now compare the last two rows on the right. I kept the same twelve facts and left out the standard number and year. When I changed technical language to everyday language, keyword hits fell from ten to two. Hybrid went from ten to nine. That’s a useful clue about wording on these twelve examples.

**出处**　closing-v1 corpus, Jieba document frequencies from preprocessing.tokens. B3 test-041, first two retrieved passages, bm25_normalized, dense_normalized and score. closing-v1 calibration.json, Recall@5 then MRR@5. December rankings.csv, 12 facts in four forms. The test set did not determine the weights.

## 12　Five ways to answer the same questions

**问答备用**　指蓝色 B3 和两个橙格。A1 只限系列，A2 仍保留提示词、引文检查和异常处理。

我先用二十道题选参数，然后把它们放到一边，另外取八十道题做正式测试。现有资料足以回答其中六十四道。另外十六道，系统应该拒答，或者请用户把问题说清楚。

I used twenty questions to choose the settings. Then I put those questions aside and tested eighty different ones. The documents could answer sixty-four. For the other sixteen, the system should decline or ask for more information.

表里每一行都是同一套程序的一种设置。五组都用 DeepSeek Flash 来回答。我们先从左到右看蓝色这一行。

Each row in this table is a different way of running the same program. I used DeepSeek Flash throughout. Let’s read the blue row from left to right.

第一列的 B3 只是这一组的名字。第二列讲的是程序凭什么把某一段排在前面。B3 既看用词是否相同，也看意思是否接近。

B3 is just the name of the group. The next column tells us how the program puts the most promising passages first. B3 looks at both the words and their meaning.

第三列讲允许查哪个版本。用户指定二〇二〇年版，B3 就只在这一版里找。最后一列讲模型最终能读到什么。B3 会再筛一遍排名前五的段落，只把看起来相关的交给模型。我把这一步叫作证据门控。

The third column asks which edition we allow. If I ask for 2020, B3 searches only that edition. The last column tells us what Flash gets to read. B3 checks the top five passages and sends only the ones that look relevant. I call that check the Evidence Gate.

再看蓝色上面两行。B1 只按关键词找，B2 只按意思找。下面两行仍用混合检索。A1 还认标准编号，但不限年份。A2 仍然核对年份，但会把检索出的最多五段全部交给模型，回答后的引用校验也照常保留。

Now look above the blue row. B1 uses words alone. B2 uses meaning alone. Below it, A1 keeps the same standard but allows any year. A2 keeps the year but passes all the search results on to Flash, up to five passages. It still checks the citations afterwards.

模型、提示词和引用检查保持一致。第一次运行失败也计入结果，重试单独保存。

I kept the same model, instructions and citation checks. If the first attempt failed, it still counted. I saved retries separately.

**出处**　Proposal, pp. 2–3, O3–O4. closing-v1 manifest, calibration.json and first-attempt results. grading_audit.json. A1 retains family filtering. A2 retains the prompt, citation checks and error handling.

## 13　What changes when I check the year?

**问答备用**　先指左边的 0/68，再指右下角两版第 3.8 条。讲到 13 和 16 时明确只看第一条检索结果。

刚才看的是能不能找到要用的段落。第二个问题看标准封面上的年份。如果标准换了一版，同一个条款号讲的内容也变了，会怎样？

So far, we’ve asked whether the system can find the right passage. My second question is about the year on the cover. What if the same clause number means something different in a newer edition?

请看左边，这次比较的是 B3 和 A1。八十道题中，有六十八道指定了版本。其中六十四道，库里有用户要的那一版。另外四道，标准编号对得上，但库里只有其他年份的版本。

I compared B3 with A1. Of the eighty questions, sixty-eight asked for a particular edition. I had the requested edition for sixty-four of them. For four, I had the right standard but the wrong year.

开启年份检查，程序在检索前就拦下了这四次请求。关掉检查，Flash 虽然读到了其他年份的材料，最后还是拒答了。所以开着和关着，初评里都没有出现用错版本作答的情况。

With the year check on, my program stopped those four requests before searching. With it off, Flash saw material from another year but still declined to answer. That’s why both groups had zero wrong-edition answers.

这里有个限制。主实验的库里，每个标准编号只有一个版本可供检索，没办法观察两版同时摆在面前时，程序会选哪一版。于是，我另外取了两版原文的节选，放在一起做检索测试。

There’s a catch. The main library had only one searchable edition of each standard. It couldn’t show how well the program chooses between two editions sitting side by side. So I set up a separate search test using excerpts from both years.

请看第 3.8 条。二〇一〇年版讲传动效率试验，二〇二〇年版讲吊弦疲劳试验。只拿条款号去找，就可能把人带到一个完全不同的试验上。

Look at clause three point eight. In 2010 it describes a test of transmission efficiency. In 2020 it describes a fatigue test for a part called a dropper. Searching by clause number alone could send us to a completely different test.

这十六次检索里，不限年份时，有十三次把正确版本的正确条款排在第一。加上年份限制后，十六次都排对了。这说明在这批例子里，版本过滤帮我们找对了原文。这组补充测试没让模型写答案，所以还不能说最终答错版本的次数减少了。

Across sixteen searches, the right clause from the right year came first thirteen times without filtering and all sixteen times with it. That tells us the filter helped find the right text here. I didn’t ask the model to write answers in this extra test.

**出处**　editions.csv, B3 and A1. clause_result.json, identifier_prefix, E2020. TB/T 2073 and 2074 (2010 and 2020), 8 topics and 16 queries. Text without identifiers yielded 8/16 versus 16/16 with eight top-score ties before filtering.

## 14　What can the Evidence Gate catch?

**问答备用**　先解释两个条件满足任意一个就放行。再指绿色和红色的 600 mm，指出两个装置不同。

门控逐段检查。举个例子，假设这道题有五个参与计算的不同词，某段文字只要包含其中一个，覆盖率就是五分之一，也就是百分之二十。这样就达到了第一道门槛。

The gate looks at each passage separately. Suppose the question has five distinct terms that count towards the check. If the passage contains one of them, that’s one out of five, or twenty percent. That is enough to pass the first test.

如果还有语义得分，就多一种通过方式。原始余弦相似度达到 0.50 也能过。两个条件满足其中一个就行。单独使用 BM25 时，只能看词项覆盖率。

If a meaning score is available, there’s another way through. A raw cosine similarity of 0.50 or more also lets a passage through. Either test is enough. With BM25 alone, only the word test is available.

门控节省四次调用，可两组都还有一条无依据回答。请看右边两台装置。

The gate saved four calls. But both settings still produced one unsupported answer. Look at the two devices on the right.

假设现在量出来刚好是六百毫米，符不符合要求？用户问的是绿色这行的导线拨线装置，要求是每侧至少六百毫米。所以，正好六百也满足这一条。

Imagine the distance is exactly six hundred millimetres. Would that meet the requirement? For the device the reader asked about, the green line says “at least six hundred on each side”. So yes, exactly six hundred counts.

红色这一行要求距中心线大于六百毫米。按这条，刚好六百就不够了。可是，这一条讲的是同一页上另一种设备，叫抬拨线装置。系统把两种设备的要求混在了一起。

The red line says “more than six hundred”. Exactly six hundred would fail that rule. But that rule belongs to a different device on the same page. The answer mixed the two together.

两条规定都提到了六百毫米，看起来都相关，所以都能通过筛选。门控没有判断出来的关键是，这条规定到底适用于哪一种设备？

Both rules mention the same number. Both look relevant enough to pass. The question the gate missed was, “Which device does this rule apply to?”

**出处**　TB/T 2180-2018, PDF p. 8, clauses 4.10.5 and 4.10.11.2. B3 and A2 test-050. analysis.json, generated_slots. First attempts and provisional support grades. Fixed-list replay appears on slide 11. closing-v1 calibration.json, 12 threshold pairs. Fixed-list replay, item_checks.json, B3 and A2. The saved rankings differed on tests 006 and 069. No new answers were generated.

## 15　First attempts and provisional scores

**问答备用**　先解释 B3 的 61/64、57/64 和 140/141，分别衡量找到原文、整题正确和有引用的说法得到支持。

我们只读 B3 这一列。第一行问的是前五段里找没找到正确原文，六十四道里有六十一道找到了。第二行问的是整道题答对没有，初评只有五十七道答对。

Let’s read just the B3 column. The first number asks whether the right passage appeared in the top five. It did for sixty-one of sixty-four questions. The next row asks whether the whole answer was correct. Only fifty-seven answers got that preliminary score.

下一行为什么又变成一百四十一？因为一句回答里可以有好几个需要核实的说法。比如拧螺栓，“缓慢施加力矩”是一条，“检查破损”又是一条。初评认为，一百四十一条带引用的说法中有一百四十条能找到支持。

Why does the next row say 141? One answer can make several claims. For the bolt, “apply torque slowly” is one claim. “Check for damage” is another. The initial grading found support for 140 of 141 claims that had citations.

四百次首次运行都参与统计，九次引用失败也包括在内。重试结果另外保存。只有题目、回答、逐条说法、状态以及证据内容和排列顺序全部一样，几次运行才能共用一个评分。

All four hundred first attempts count, including nine citation failures. I recorded the retries separately. Two runs share a grade only if the question, answer, individual claims, status and evidence in the same order all match.

二百四十条记录各对应一次运行，另外五十六条记录覆盖剩余的一百六十次，加起来就是二百九十六条评分。隐藏组名能让评分时少一条提示，但消除不了同一个助手参与出题和评分带来的偏差。我的复核还没有完成，而且我已经看过结果，之后做的是事后自查。

Two hundred and forty records cover one attempt each. Another fifty-six cover the remaining one hundred and sixty. That makes 296 grades. Hiding the group names reduced one clue for the grader. It couldn’t remove the bias of using the same assistant twice. My own review is still pending, and I have already seen the results.

**出处**　measured_results.json, configurations. grading_audit.json, 296 masked records. Frozen snapshot with ordered document, location and text comparisons. 534 claims checked in the record mapping. Nine retries excluded.

## 16　Flash alone and the full system

**问答备用**　被问到“为什么不直接用 DeepSeek”时指两根柱子。这里是十二月补充实验，和十一月主实验的 57/64 分开讲。

我想知道，用户已经能直接问 Flash 了，再用我这套系统能多得到什么？十二月，我用两种方式回答同样的六十四道题。这些题所需的信息都能在资料里找到。

I wanted to know what a reader gains by using my system instead of asking Flash directly. In December, I tried both approaches on the same sixty-four questions. I knew the documents contained the information needed to answer them.

直接问 Flash 时，我没给它标准文档，也没要求它引用原文。按初评，它完整答对了六道。用完整系统时，用户收到了五十五条回答，其中五十二条答全了问题要求的内容。再逐条核对引文，其中四十八条的每个说法都能得到支持。

When I asked Flash directly, I gave it no documents and didn’t ask for citations. It answered six questions completely. With my full system, fifty-five answers reached the reader. Fifty-two covered everything the question asked for. In forty-eight of those, the citations supported every claim.

我还在同一个资料库里另出了三十二道题。初评里，直接问模型答全三道，完整系统答全二十八道。这两组比较中完整系统表现都更好。不过，提示词和校验流程也变了，所以不能把全部差距都算成检索的作用。同一个 AI 助手参与了出题和初评，我还需要亲自复核。

I also tried thirty-two new questions from the same library. The initial scores were three complete answers and twenty-eight. Both comparisons favour the full system here. The prompts and checks changed too, so I can’t give all the credit to search alone. The same AI assistant drafted the questions and graded the answers. I still need to review those scores.

**出处**　December Flash supplement, pp. 1–2. E1 and E4–5, tables/breakdown.csv, all rows. B3 minus D0, tables/paired.csv, strict_complete. Scores remain provisional.

## 17　What could bias the results?

**问答备用**　保留原始评分，明确同一助手初评与本人事后复核的局限。暂缓展示是后续检查，不能回写首次结果。

我隐藏了配置名称，但同一个 AI 助手参与出题和评分，仍可能偏向熟悉的措辞。初评没有独立性保证。

I hid the group names, but the same AI assistant prepared the questions and judged the answers. It may favour familiar wording. I cannot claim an independent assessment.

四百次首次运行都参与统计，九次引用失败也包括在内。重试结果另外保存。只有题目、回答、逐条说法、状态以及证据内容和排列顺序全部一样，几次运行才能共用一个评分。

All four hundred first attempts count, including nine citation failures. I recorded the retries separately. Two runs share a grade only if the question, answer, individual claims, status and evidence in the same order all match.

二百九十六条评分里，二百四十条各对应一次，另五十六条覆盖剩余一百六十次。我计划对照原文并记录每处分歧。由于我看过结果，这属于本人事后复核。

Of 296 grades, 240 cover one attempt each, and 56 cover the other 160 attempts. I plan to review the original sources and record every disagreement. I have seen the scores, so this will be a retrospective check by one person.

另一个风险是展示时误拦。我对六十四条保存的回复使用后来的检查规则，十二条触发警告，其中九条原本初评正确。这个检查没有改写主实验。

There is a separate risk when the app checks symbols. I ran the newer checks on 64 saved replies. Twelve triggered a warning, including nine that initially counted as correct. These warnings do not change the original scores.

**出处**　measured_results.json, configurations. grading_audit.json, 296 masked records. Frozen snapshot with ordered document, location and text comparisons. 534 claims checked in the record mapping. Nine retries excluded. Display-population.csv, stored November B3 replies.
