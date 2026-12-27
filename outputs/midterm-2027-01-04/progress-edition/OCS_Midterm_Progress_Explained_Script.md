# 中期答辩逐页双语讲稿

详讲稿　 /　 自主控制时间

第 1–8 页是英文主讲，中文逐段对照。第 9 页起是备答，按现场问题选用。指图提示和出处不用念。

## 01　Midterm presentation

**英文主讲**　不展开背景。先让老师知道随后能看到实际系统。

Good morning. I’m Junkai Huang. I’ve built a system that helps people look up requirements in railway overhead line standards. I’ll start with what works today, show you the application and explain what I found when I tested it.

各位老师好，我是黄俊凯。我的系统帮助读者查接触网标准里的具体要求。今天先汇报已经完成的工作，再通过软件画面演示，最后讲测试中发现的问题。

**出处**　Project title and objectives. ELEC3801 Project Proposal Form, pp. 1–2. SWJTU presentation template, cover.

## 02　What I have built so far

**英文主讲**　先指前两行的成品，然后沿着状态列往下看。讲到人工复核时停一下。

This table compares the plan with the work I can show you today. Start with the first two rows. I’ve built the library and connected it to the application. A reader can ask a question and open the exact page I used as evidence.

这张表把开题计划和目前能展示的成果放在了一起。先看前两行，我已经建好了资料库，也把它接进了应用。用户可以提问，还可以从回答直接查到原文。

The next two rows show the testing work. I prepared a set of one hundred questions with AI assistance. Twenty helped me choose the settings. The other eighty went through five versions of the same program, giving four hundred first attempts.

接下来两行讲测试。在 AI 助手协助下准备了一百道题，二十道用来选参数，另外八十道分别用五种设置跑一遍，一共四百次首次运行。

The tests have run, but I still need to check the questions and grades myself. Each standard in the main library also has only one searchable edition. That limits what I can say about choosing between two years.

程序已经跑完，题目和评分仍然需要我亲自复核。另外主库里每份标准只有一个版本能查，所以还不能充分评价多个年份同时存在时的效果。

The last row covers the report and demonstration recording. I have drafts of both. I’ll update them after the review. Let’s look at the library first.

最后一行是报告和演示录屏，目前都有初稿。复核之后还要更新。下面先看资料库。

**出处**　Proposal O1–O5. Corpus manifest, closing-v1, grading audit and December Flash report and visual draft.

## 03　From source files to searchable passages

**英文主讲**　先看左边筛选过程，再指右侧真实界面上的三个计数。15 个原文件中有一本合订本，入选的 11 个分部分标准有各自编号。

I first screened 1,051 PDF and Word files. The number on the first line counts files, including duplicates and material that did not qualify. The search produced 138 candidates, including individually numbered parts from a collection.

第一行的一千零五十一指筛查过的文件数，里面还有重复文件和不符合条件的材料。初筛整理出一百三十八个候选条目，其中包括从合订本中拆出的独立编号标准。

I excluded drafts and files that gave me too little readable text. That left twenty-seven eligible editions. I selected twenty-five, within the range in my proposal, and kept two in reserve.

排除草稿和提取不出足够正文的文件等情况后，有二十七份符合筛选规则。我按开题计划选了二十五份，留下两份备用。

On the right you can see the import screen. More documents can go into the application later. For a fair comparison, I kept the test library fixed.

右边是实际的资料导入界面。以后还可以添加新资料。为了让各组比较公平，这次用的实验库保持固定。

Look at the short passage below it. A reader needs this one definition, not a whole book. I divided the library into 3,341 passages and stored a vector for each one so the program could search by meaning. The page and edition stay with each passage.

请看下方的一小段原文。用户可能只需要查这一个定义。我把资料拆成三千三百四十一段，给每一段存了一个向量，用于按意思检索。每段还带着原页码和版本信息。

**出处**　Proposal O1. Research corpus manifest and candidate inventory, 12 Nov 2026. Local library tab, demo snapshot. TB/T 2074-2020, cover and clause 3.4.

## 04　How the system finds evidence

**英文主讲**　先看左边处理顺序，再指右边三行。Dense 比较向量方向的计算叫余弦相似度。

How accurate must a measuring instrument be? My program checks the requested edition before searching.

假设我问，测量仪器的精度要达到什么要求？程序先核对我指定的版本，再去找相关段落。

Imagine searching a book for a word. You could look for “test”, but that word appears in hundreds of passages. “Accuracy” gives you a much better clue.

假设你在翻一本标准。搜“试验”会翻出很多段，光看这个词很难挑出我们要的那一段。换成“精度”，范围就小多了。

That’s the idea behind BM25. I use a tool called Jieba to split Chinese text into words. My program gives a passage more points when it matches a word that few other passages contain. Here, BM25 put the accuracy requirement first.

这就是 BM25 的基本思路。我用一个叫“结巴”的工具把中文切成词。一个词在其他段落里越少见，匹配到它时，加的分就越多。在这道题里，BM25 把仪器精度的要求排在了第一。

But what if I ask “How close must the reading be?” without using the word “accuracy”? That’s where Dense search can help. I use a model called BGE-M3 to turn each passage into a list of numbers in advance. When a question comes in, I use the same model to turn it into a list too. We call these lists vectors.

可我要是换个问法，问“读数要多接近真实值”，整句话里根本没出现“精度”呢？这时候就可以试试 Dense，也就是向量检索。我提前用 BGE-M3 把每段原文变成一串数字。等用户提问时，再用同一个模型把问题也变成一串数字。这样的一串数字就叫向量。

Think of each vector as an arrow. Dense gives a higher score to arrows that point in similar directions. That comparison is called cosine similarity.

可以把每个向量想成一支箭。问题和段落这两支箭指的方向越接近，Dense 给的分就越高。这里比较方向的方法叫余弦相似度。

For Hybrid, I put the keyword score and meaning score on a common scale from zero to one. I then average them for each passage. That gives me a single list to search through.

混合检索会把关键词分数和语义分数各自缩放到零到一，再求平均，这样每段只有一个综合分，按这个分数排队。

The Evidence Gate screens the top five passages. If none looks relevant, it stops. Otherwise, DeepSeek writes an answer from the passages that pass. My program then checks the citations.

证据门控会把排在最前面的五段再筛一遍。如果没有一段看起来相关，就停下来。否则，DeepSeek 根据筛出来的原文写回答，程序再检查它的引用。

I’ll show you what a reader sees, using a question from the same standard.

下面我用同一份标准里的另一道题，展示读者实际看到的画面。

**出处**　OCS QA, preprocessing.py, retrieval.py, grounding.py and quantities.py. Frozen settings, closing-v1 calibration.

## 05　A question, an answer and the original page

**英文主讲**　按编号指图，绿色区域是回答，来源 1 对应下方的原件。给评委几秒钟看“缓慢施加”和“破损”。截图来自 12 月 26 日 Flash 回放。

Here’s the system I built. It can now search twenty-five standards. I took this screenshot after asking a question about a bolt.

这就是我做出来的系统。目前它能检索二十五份标准。屏幕上是我用它查询螺栓试验要求时的截图。

Look at the question at the top. During a test, how should I tighten the bolt, and what should I check afterwards? I asked for the 2020 edition of this standard.

请看最上面的问题。做紧固力矩试验时，螺栓该怎么拧？拧完要检查什么？我还在问题里指定了这份标准的二〇二〇年版。

I split the documents into short sections so the program can search them one at a time. I call each section a passage. For this question, the program looks for passages in the 2020 edition. It gives those passages to DeepSeek, the model that writes the answer. You can see its answer in green. Apply the turning force slowly, then check the parts for damage.

我先把文档拆成一小段一小段，方便程序逐段查找。这道题，程序先在指定的二〇二〇年版里找相关段落，再把这些段落交给负责写答案的模型 DeepSeek。绿色区域就是它的回答。简单说，要慢慢施加力矩，再检查零件有没有破损。

How can I check that? I open the citation below the answer. It takes me to page six of the PDF. Look at the original text at the bottom. Clause three point four gives both instructions.

那我怎么知道它说得对不对？我点开回答下方的引用，就能看到 PDF 第六页。请看屏幕最下方的原文，第 3.4 条里，“缓慢施加”和检查“破损”这两点都能找到。

Both instructions appear in the original text. That makes this answer easy to verify. But what if the program finds the right page and reads a symbol incorrectly?

两点要求都能在原文里核实。那如果程序找对了原文，偏偏把一个符号认错了呢？

**出处**　TB/T 2074-2020, clause 3.4, PDF p. 6 (printed p. 2). 26 Dec Flash replay, test-003. Corpus manifest and closing-v1 index. English wording summarises the Chinese text.

## 06　When the program misreads a symbol

**英文主讲**　先指原文和两个不同符号，再指右侧警告。新检查用于生成后的展示环节，与生成前的门控分开。十一月正确回答来自存档，右图是十二月单独回放。

Let’s stay with the same test. This time I asked how accurate the measuring instrument had to be. Look at the original page at the top. It says the accuracy must be better than plus or minus three percent.

还是刚才那个试验。这次我问的是，测量用的仪器要多准？请看上面的原文，标准写的是“精度优于正负百分之三”。

On the left, you can see the plus or minus sign in green. When my program copied the words out of the PDF, it turned that sign into the Chinese character in red. They look very similar, but only the green one means plus or minus.

左边绿色的是正负号。我的程序把 PDF 里的文字提取出来时，却把它读成了旁边红色的汉字“士”。它们看起来很像，但只有绿色的符号表示正负。

In November, DeepSeek Flash gave the right answer. Later, I added a check that compares numbers, signs and units in an answer with the text my program extracted. I tried that check on the saved answer.

十一月做实验时，DeepSeek Flash 这道题答对了。后来，我给系统加了一步检查，把答案里的数字、符号和单位跟程序提取出来的文字逐一核对。我拿当时保存的回答试了一遍。

The check caught a difference. It held back a correct answer because the copy it used for comparison was wrong. On the right, a separate run in December shows the warning a reader sees.

程序发现两边的符号对不上，就把正确答案拦了下来。这次错在用来核对的那份文字。右边是十二月另一次运行的截图，用户会看到提示，请他回到原件核对。

A warning tells the reader to inspect the PDF. It can't tell us which side is wrong. To measure the rest of the system, I also tested how it finds passages before writing an answer.

警告的作用是请读者查看原件。它无法单独判断究竟哪一边错了。除了回答后的核对，我还测试了回答前的原文检索。

**出处**　TB/T 2074-2020, clause 5.6.2, PDF p. 10. Archived B3 test-041 and display-population.csv. Later checks on 64 displayed replies flagged 7 symbol, 3 quantity, 1 range and 1 device issue. The Flash screenshot is from the separate 26 December E1 run, test-041.B3.1.

## 07　What the November tests showed

**英文主讲**　指顶行区分开发题和测试题，左图先解释命中，再报数字。右边两个四次指不同请求，不能相加。底部评分局限必须说明。

I used twenty questions to choose the settings. Then I put those questions aside and tested eighty different ones. The documents could answer sixty-four. For the other sixteen, the system should decline or ask for more information.

我先用二十道题选参数，然后把它们放到一边，另外取八十道题做正式测试。现有资料足以回答其中六十四道。另外十六道，系统应该拒答，或者请用户把问题说清楚。

Five groups took the same eighty questions. That gives four hundred first attempts, including nine that failed the citation check. I kept all nine in the results.

五组都做同样的八十道题，一共四百次首次运行。其中九次没通过引用校验，我也把它们保留在了统计里。

Now look at the chart. Here I counted a hit if the right passage appeared anywhere in the first five. On the left, out of sixty-four questions, BM25 found it sixty-two times, Dense forty-nine, and Hybrid sixty-one. So BM25 led Hybrid by just one question.

再看下面的图。这里判断的是正确段落有没有进入前五名，进了就算一次命中。左边六十四道题，BM25 命中六十二道，Dense 四十九道，Hybrid 六十一道。所以在这批题上，BM25 比 Hybrid 多找到一道。

That chart measures search. It tells us whether the answer was within reach. I still had to check whether the model actually used the right part of the text.

这张图只看检索。能找到只说明有机会答对，还要检查模型实际有没有用对。

The year check stopped four requests for missing editions. Screening saved four model calls. The same AI assistant drafted the questions and graded the answers, so the grades are provisional.

年份检查提前拦下了四次资料库里没有指定版本的请求。证据筛选省了四次模型调用。同一个 AI 助手参与了出题和评分，所以回答的评分还只是初评。

These are two different groups of four questions. The year check catches missing editions. The gate stops requests with no relevant evidence. Both gate settings still produced one unsupported answer in eighty attempts.

这两次提到的四道题是不同的。年份检查拦下的是缺版请求，门控拦下的是一段相关证据都没有的请求。开关门控两组各有一次回答缺少依据。

**出处**　November closing-v1 measured_results.json. B1, B2, B3, A1 and A2. editions.csv and item_checks.json. Top five before screening.

## 08　What remains before submission

**英文主讲**　指 Week 20 两项复核任务。最后停在本页，按评委问题跳转到隐藏页。

My next job is to check the scores myself. By week twenty, I plan to compare all one hundred questions with the original documents, including the units and the conditions that go with each number.

接下来，我要亲自复核这批结果。我计划到第二十周，逐题把一百道题和标准原文对一遍，特别注意每个数值的单位和适用条件。

You may wonder why there are four hundred attempts but only two hundred and ninety-six records to review. Sometimes two settings gave exactly the same answer to the same question, with the same evidence and status. Those attempts share one grade. I’ll review each grade and report what changes.

大家可能会问，为什么跑了四百次，却只有二百九十六条评分需要复核？因为同一道题用不同设置跑，有时回答、具体说法、证据及其顺序和运行状态都完全相同。这样的几次运行共用一条评分。我会逐条复核，并记录哪些判断发生了变化。

In week twenty-one, I’ll update the report and record the narration. By week twenty-four, I’ll check the final files and test the system again. This tool helps people study standards. It cannot authorise a railway operation. Thank you. I welcome your questions.

第二十一周修改报告并录制解说，第二十四周核对提交文件，再测试系统。工具用于学习和查阅标准，不承担铁路运营决策。谢谢各位老师，欢迎提问。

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
