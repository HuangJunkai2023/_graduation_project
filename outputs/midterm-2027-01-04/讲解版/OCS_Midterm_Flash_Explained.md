# 中期答辩逐页详讲稿

Flash 演示版

第 1–8 页是英文主讲，中文逐段对照。第 9 页起是备答，按现场问题选用。指图提示和出处不用念。

## 01　Midterm presentation

**英文主讲**　开场说清路线，讲到“怎么看出回答有没有依据”时翻到系统截图。下午场用 Good afternoon。

Good morning. I’m Junkai Huang. My project is about the overhead contact system. That’s the equipment above the railway tracks that supplies power to a train.

各位老师好，我是黄俊凯。我的毕设研究的是铁路接触网，也就是铁轨上方给列车供电的那套设备。

A standard is a document that sets out requirements, such as how to test a part. I’ve built a system that answers questions about these documents. It also shows you where the answer comes from, so you can check it yourself.

标准就是一份写清楚具体要求的文件，比如一个零件应该怎么做试验。目前，我已经做出了一套接触网标准问答系统。你可以向它提问，拿到回答以后，还可以直接找到对应的标准原文，自己核对。

I’ll start by showing you what it can do. Then I’ll show you a problem I found, how I tested the system, and what I still need to check.

接下来，我先用一个实际例子展示系统现在能做到什么。然后，我会介绍使用中发现的一个问题、我做了哪些实验，以及接下来还需要核实什么。

**出处**　Project title and objectives. ELEC3801 Project Proposal Form, pp. 1–2. SWJTU presentation template, cover.

## 02　A working system for 25 standards

**英文主讲**　先指最上方的问题，再指绿色回答。说到 page six 时指下方 3.4 条的“缓慢施加”和“破损”。这是12 月 26 日 Flash 回放截图。

Here’s the system I built. It can now search twenty-five standards. I took this screenshot after asking a question about a bolt.

这就是我做出来的系统。目前它能检索二十五份标准。屏幕上是我用它查询螺栓试验要求时的截图。

Look at the question at the top. During a test, how should I tighten the bolt, and what should I check afterwards? I asked for the 2020 edition of this standard.

请看最上面的问题。做紧固力矩试验时，螺栓该怎么拧？拧完要检查什么？我还在问题里指定了这份标准的二〇二〇年版。

I split the documents into short sections so the program can search them one at a time. I call each section a passage. For this question, the program looks for passages in the 2020 edition. It gives those passages to DeepSeek, the model that writes the answer. You can see its answer in green. Apply the turning force slowly, then check the parts for damage.

我先把文档拆成一小段一小段，方便程序逐段查找。这道题，程序先在指定的二〇二〇年版里找相关段落，再把这些段落交给负责写答案的模型 DeepSeek。绿色区域就是它的回答。简单说，要慢慢施加力矩，再检查零件有没有破损。

How can I check that? I open the citation below the answer. It takes me to page six of the PDF. Look at the original text at the bottom. Clause three point four gives both instructions.

那我怎么知道它说得对不对？我点开回答下方的引用，就能看到 PDF 第六页。请看屏幕最下方的原文，第 3.4 条里，“缓慢施加”和检查“破损”这两点都能找到。

In this case, I can check the answer in a few seconds. But what happens if the system finds the right page and misreads just one symbol?

这个例子里，我很快就能核实答案。可是，如果系统找对了页码，偏偏把里面一个符号读错了，会发生什么？

**出处**　TB/T 2074-2020, clause 3.4, PDF p. 6 (printed p. 2). 26 Dec Flash replay, test-003. Corpus manifest and closing-v1 index. English wording summarises the Chinese text.

## 03　When a symbol needs a second look

**英文主讲**　依次指原文、绿色 ±、红色汉字“士”和右侧警告。强调十一月的存档复检和十二月的界面演示是两件事。

Let’s stay with the same test. This time I asked how accurate the measuring instrument had to be. Look at the original page at the top. It says the accuracy must be better than plus or minus three percent.

还是刚才那个试验。这次我问的是，测量用的仪器要多准？请看上面的原文，标准写的是“精度优于正负百分之三”。

On the left, you can see the plus or minus sign in green. When my program copied the words out of the PDF, it turned that sign into the Chinese character in red. They look very similar, but only the green one means plus or minus.

左边绿色的是正负号。我的程序把 PDF 里的文字提取出来时，却把它读成了旁边红色的汉字“士”。它们看起来很像，但只有绿色的符号表示正负。

In November, DeepSeek Flash gave the right answer. Later, I added a check that compares numbers, signs and units in an answer with the text my program extracted. I tried that check on the saved answer.

十一月做实验时，DeepSeek Flash 这道题答对了。后来，我给系统加了一步检查，把答案里的数字、符号和单位跟程序提取出来的文字逐一核对。我拿当时保存的回答试了一遍。

The check caught a difference. It held back a correct answer because the copy it used for comparison was wrong. On the right, a separate run in December shows the warning a reader sees.

程序发现两边的符号对不上，就把正确答案拦了下来。这次错在用来核对的那份文字。右边是十二月另一次运行的截图，用户会看到提示，请他回到原件核对。

I checked sixty-four saved replies this way. The new checks flagged twelve. Nine of those had originally received a correct score. So a warning means we should look again. It doesn’t tell us which side is wrong.

我用这套新检查复查了六十四条之前展示过的回复。十二条触发了警告，其中九条在初评时判为正确。所以，看到警告只说明值得再核对，光凭警告还不知道哪一边错了。

**出处**　TB/T 2074-2020, clause 5.6.2, PDF p. 10. Archived B3 test-041 and display-population.csv. Later checks on 64 displayed replies flagged 7 symbol, 3 quantity, 1 range and 1 device issue. The Flash screenshot is from the separate 26 December E1 run, test-041.B3.1.

## 04　Five ways to answer the same 80 questions

**英文主讲**　按表头从左向右读蓝色 B3 行，再指 A1 和 A2 的橙色格子。强调同一批题、同一个模型，最后交代初评分的局限。

That check runs after the model writes an answer. My main experiment asks an earlier question. Before the model starts writing, which parts of the standard should it read?

刚才那道检查发生在模型写完答案之后。我的主实验往前看了一步。在模型动笔之前，我们到底应该让它读标准里的哪些段落？

I used twenty questions to choose the settings. Then I put those questions aside and tested eighty different ones. The documents could answer sixty-four. For the other sixteen, the system should decline or ask for more information.

我先用二十道题选参数，然后把它们放到一边，另外取八十道题做正式测试。现有资料足以回答其中六十四道。另外十六道，系统应该拒答，或者请用户把问题说清楚。

Each row in this table is a different way of running the same program. I used DeepSeek Flash throughout. Let’s read the blue row from left to right.

表里每一行都是同一套程序的一种设置。五组都用 DeepSeek Flash 来回答。我们先从左到右看蓝色这一行。

B3 is just the name of the group. The next column tells us how the program puts the most promising passages first. B3 looks at both the words and their meaning.

第一列的 B3 只是这一组的名字。第二列讲的是程序凭什么把某一段排在前面。B3 既看用词是否相同，也看意思是否接近。

The third column asks which edition we allow. If I ask for 2020, B3 searches only that edition. The last column tells us what Flash gets to read. B3 checks the top five passages and sends only the ones that look relevant. I call that check the Evidence Gate.

第三列讲允许查哪个版本。用户指定二〇二〇年版，B3 就只在这一版里找。最后一列讲模型最终能读到什么。B3 会再筛一遍排名前五的段落，只把看起来相关的交给模型。我把这一步叫作证据门控。

Now look above the blue row. B1 uses words alone. B2 uses meaning alone. Below it, A1 keeps the same standard but allows any year. A2 keeps the year but passes all the search results on to Flash, up to five passages. It still checks the citations afterwards.

再看蓝色上面两行。B1 只按关键词找，B2 只按意思找。下面两行仍用混合检索。A1 还认标准编号，但不限年份。A2 仍然核对年份，但会把检索出的最多五段全部交给模型，回答后的引用校验也照常保留。

Five groups took the same eighty questions. That gives four hundred first attempts, including nine that failed the citation check. I kept all nine in the results.

五组都做同样的八十道题，一共四百次首次运行。其中九次没通过引用校验，我也把它们保留在了统计里。

One limitation matters here. The same AI assistant drafted the questions and graded the answers. I hid the group names, but the assistant could still favour its own wording. The scores are preliminary until I check them against the original pages.

这里有一个影响评分可信度的限制。同一个 AI 助手起草了题目，也给回答打了初分。虽然我隐藏了组名，它仍可能偏向自己熟悉的表述。所以这些评分目前只能算初步结果，还需要我对照原文复核。

**出处**　Proposal, pp. 2–3, O3–O4. closing-v1 manifest, calibration.json and first-attempt results. grading_audit.json. A1 retains family filtering. A2 retains the prompt, citation checks and error handling.

## 05　RQ1 Which search found the right passage?

**英文主讲**　先讲 Q041 第一名为什么不同，再读下面的图。表格看第一名，柱状图看前五名，两个判定标准要分清。

My first question was simple. Which search method finds the passage we need? Think back to the question about the accuracy of the torque tester.

第一个研究问题很直接，哪种找法更容易找到我们需要的原文？我们回到刚才那道题，扭矩测试仪到底要多准？

Imagine searching a book for a word. You could look for “test”, but that word appears in hundreds of passages. “Accuracy” gives you a much better clue.

假设你在翻一本标准。搜“试验”会翻出很多段，光看这个词很难挑出我们要的那一段。换成“精度”，范围就小多了。

That’s the idea behind BM25. I use a tool called Jieba to split Chinese text into words. My program gives a passage more points when it matches a word that few other passages contain. Here, BM25 put the accuracy requirement first.

这就是 BM25 的基本思路。我用一个叫“结巴”的工具把中文切成词。一个词在其他段落里越少见，匹配到它时，加的分就越多。在这道题里，BM25 把仪器精度的要求排在了第一。

But what if I ask “How close must the reading be?” without using the word “accuracy”? That’s where Dense search can help. I use a model called BGE-M3 to turn each passage into a list of numbers in advance. When a question comes in, I use the same model to turn it into a list too. We call these lists vectors.

可我要是换个问法，问“读数要多接近真实值”，整句话里根本没出现“精度”呢？这时候就可以试试 Dense，也就是向量检索。我提前用 BGE-M3 把每段原文变成一串数字。等用户提问时，再用同一个模型把问题也变成一串数字。这样的一串数字就叫向量。

Think of each vector as an arrow. Dense gives a higher score to arrows that point in similar directions. That comparison is called cosine similarity.

可以把每个向量想成一支箭。问题和段落这两支箭指的方向越接近，Dense 给的分就越高。这里比较方向的方法叫余弦相似度。

Look at the units in the last column. Dense put a limit in newton metres first. That tells us how much the torque can vary. We asked about the accuracy of the instrument, which the standard gives as a percentage.

请看最后一列的单位。Dense 排第一的段落用的是牛米，讲的是扭矩本身允许偏差多少。我们问的是仪器测得准不准，标准用百分数来表示。两段都在谈误差，回答的却是两个不同的问题。

Hybrid puts both scores on a scale from zero to one and takes their average. That brought the accuracy passage back to first place.

Hybrid 就是把两种分数分别换算到零到一的范围，再取平均。这样一来，仪器精度这段又回到了第一名。

Now look at the charts. Here I counted a hit if the right passage appeared anywhere in the first five. On the left, out of sixty-four questions, BM25 found it sixty-two times, Dense forty-nine, and Hybrid sixty-one. So BM25 led Hybrid by just one question.

再看下面的图。这里判断的是正确段落有没有进入前五名，进了就算一次命中。左边六十四道题，BM25 命中六十二道，Dense 四十九道，Hybrid 六十一道。所以在这批题上，BM25 比 Hybrid 多找到一道。

On the right, I tried twelve everyday questions without a standard number or year. Hybrid found nine, Dense eight and BM25 only two. I also changed the standards, so this small test gives me a reason to study wording more closely.

右边另外选了十二道口语化的问题，也没给标准编号和年份。Hybrid 找到九道，Dense 八道，BM25 只找到两道。这批题涉及的标准也换了，所以我还要单独研究换个问法究竟有多大影响。

**出处**　closing-v1, test-041, B1/B2/B3 retrieved_sources before the gate. TB/T 2074-2020, PDF p. 10. ocs_qa/preprocessing.py and retrieval.py. November measured_results.json, Recall@5. December rankings.csv, 12 open-plain queries. See slide 10 for the same facts across four wordings.

## 06　RQ2 Did filtering prevent wrong-edition answers?

**英文主讲**　先指左边的 0/68，再指右下角两版第 3.8 条。讲到 13 和 16 时明确只看第一条检索结果。

So far, we’ve asked whether the system can find the right passage. My second question is about the year on the cover. What if the same clause number means something different in a newer edition?

刚才看的是能不能找到要用的段落。第二个问题看标准封面上的年份。如果标准换了一版，同一个条款号讲的内容也变了，会怎样？

I compared B3 with A1. Of the eighty questions, sixty-eight asked for a particular edition. I had the requested edition for sixty-four of them. For four, I had the right standard but the wrong year.

请看左边，这次比较的是 B3 和 A1。八十道题中，有六十八道指定了版本。其中六十四道，库里有用户要的那一版。另外四道，标准编号对得上，但库里只有其他年份的版本。

With the year check on, my program stopped those four requests before searching. With it off, Flash saw material from another year but still declined to answer. That’s why both groups had zero wrong-edition answers.

开启年份检查，程序在检索前就拦下了这四次请求。关掉检查，Flash 虽然读到了其他年份的材料，最后还是拒答了。所以开着和关着，初评里都没有出现用错版本作答的情况。

There’s a catch. The main library had only one searchable edition of each standard. It couldn’t show how well the program chooses between two editions sitting side by side. So I set up a separate search test using excerpts from both years.

这里有个限制。主实验的库里，每个标准编号只有一个版本可供检索，没办法观察两版同时摆在面前时，程序会选哪一版。于是，我另外取了两版原文的节选，放在一起做检索测试。

Look at clause three point eight. In 2010 it describes a test of transmission efficiency. In 2020 it describes a fatigue test for a part called a dropper. Searching by clause number alone could send us to a completely different test.

请看第 3.8 条。二〇一〇年版讲传动效率试验，二〇二〇年版讲吊弦疲劳试验。只拿条款号去找，就可能把人带到一个完全不同的试验上。

Across sixteen searches, the right clause from the right year came first thirteen times without filtering and all sixteen times with it. That tells us the filter helped find the right text here. I didn’t ask the model to write answers in this extra test.

这十六次检索里，不限年份时，有十三次把正确版本的正确条款排在第一。加上年份限制后，十六次都排对了。这说明在这批例子里，版本过滤帮我们找对了原文。这组补充测试没让模型写答案，所以还不能说最终答错版本的次数减少了。

**出处**　editions.csv, B3 and A1. clause_result.json, identifier_prefix, E2020. TB/T 2073 and 2074 (2010 and 2020), 8 topics and 16 queries. Text without identifiers yielded 8/16 versus 16/16 with eight top-score ties before filtering.

## 07　RQ3 Did screening reduce unsupported answers?

**英文主讲**　先看左边 70 和 74，再看两个 1/80。右边把手指放在两个符号之间，问完 exactly 600 后停一下。

For my third question, I compared B3 with A2. I wanted to know whether screening the passages could stop the model from saying things the standard doesn’t support. Remember the Evidence Gate from the blue row? If no passage looks relevant, the program stops before calling Flash.

第三个问题，我比较的是 B3 和 A2。先把段落筛一遍，能不能让模型少说一些原文没有依据的话？还记得蓝色那行的证据门控吗？如果一段相关文字都没筛出来，程序就停在这里，不再调用 Flash。

For example, suppose someone asks about tomorrow’s weather. A railway standard can’t tell us that. Look at the first row on the left. The gate cut the number of calls from seventy-four to seventy. That saved four calls on questions outside the scope of the library.

比如有人问明天的天气，铁路标准当然回答不了。请看左边第一行。开启门控后，调用次数从七十四次降到七十次，省下来的四次都对应这类超出资料范围的问题。

Now look one row down. Both groups still gave one unsupported answer in eighty attempts. The last two rows also match. Both groups correctly stopped or asked for clarification on fourteen of sixteen questions. Neither refused any of the sixty-four answerable ones. So what went wrong on that one answer?

再往下看一行。两组各跑八十道题，初评里都还有一条回答包含原文不支持的内容。最下面两行也相同。十六道应该拒答或澄清的题，两组都处理对了十四道。六十四道能答的题，两组都没有误拒答。那刚才那条缺少依据的回答究竟错在哪儿？请看右边这个例子。

Imagine the distance is exactly six hundred millimetres. Would that meet the requirement? For the device the reader asked about, the green line says “at least six hundred on each side”. So yes, exactly six hundred counts.

假设现在量出来刚好是六百毫米，符不符合要求？用户问的是绿色这行的导线拨线装置，要求是每侧至少六百毫米。所以，正好六百也满足这一条。

The red line says “more than six hundred”. Exactly six hundred would fail that rule. But that rule belongs to a different device on the same page. The answer mixed the two together.

红色这一行要求距中心线大于六百毫米。按这条，刚好六百就不够了。可是，这一条讲的是同一页上另一种设备，叫抬拨线装置。系统把两种设备的要求混在了一起。

Both rules mention the same number. Both look relevant enough to pass. The question the gate missed was, “Which device does this rule apply to?”

两条规定都提到了六百毫米，看起来都相关，所以都能通过筛选。门控没有判断出来的关键是，这条规定到底适用于哪一种设备？

**出处**　TB/T 2180-2018, PDF p. 8, clauses 4.10.5 and 4.10.11.2. B3 and A2 test-050. analysis.json, generated_slots. First attempts and provisional support grades. Fixed-list replay appears on slide 11.

## 08　What the tests show and what remains

**英文主讲**　先回扣第 2 页，随后指右侧计划。讲完留在本页，后面按评委问题选用。

Let me come back to the bolt example. We could check the answer because the system showed us the original page. We’ve now seen two reasons to read it carefully. A symbol can change when we copy the text, and a rule on the right page can still refer to the wrong device.

回到一开始的螺栓试验。系统把原文放在答案旁边，我们才有机会自己核对。为什么还要仔细看？因为提取文字时一个符号就可能变样，找对了页码也可能把另一台设备的规定套过来。

Here’s what my tests tell me so far. On the main questions, keyword search found one more passage than Hybrid. Checking the year stopped four searches for missing editions. Screening saved four model calls, but it missed the device mix-up.

目前的实验告诉我，主测试中关键词检索比混合检索多命中一道题。年份检查提前拦下了四次缺少指定版本的请求。证据门控省下四次模型调用，但没识别出设备混淆的问题。

My next job is to check the scores myself. By week twenty, I plan to compare all one hundred questions with the original documents, including the units and the conditions that go with each number.

接下来，我要亲自复核这批结果。我计划到第二十周，逐题把一百道题和标准原文对一遍，特别注意每个数值的单位和适用条件。

You may wonder why there are four hundred attempts but only two hundred and ninety-six records to review. Sometimes two settings gave exactly the same answer to the same question, with the same evidence and status. Those attempts share one grade. I’ll review each grade and report what changes.

大家可能会问，为什么跑了四百次，却只有二百九十六条评分需要复核？因为同一道题用不同设置跑，有时回答、具体说法、证据及其顺序和运行状态都完全相同。这样的几次运行共用一条评分。我会逐条复核，并记录哪些判断发生了变化。

I’ll use that review to prepare my report and video. The system is for studying standards. It can help a reader find the rule and check it. Decisions about real railway operations remain outside this project. Thank you. I’m happy to take your questions.

复核之后，我会整理报告和演示视频。这套系统用于学习和查询标准，帮助读者找到条文、核对依据。实际铁路运营决策不在本项目的使用范围内。谢谢各位老师，欢迎提问。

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

## 10　How Hybrid combines the two scores

**问答备用**　如果问为什么混合检索有时能纠正 Dense 的结果，先按行看两个候选，再解释为什么各占一半。表中数值做过四舍五入。

可以把每个段落看成拿到了两门成绩。一门看关键词对不对得上，另一门看意思近不近。这两门原来的计分方式不同，所以我先把两组分数分别换算到零到一之间。

Let’s give each passage two marks. One measures the match between words. The other measures how close the meanings are. The two methods use different scales, so I first put each set of marks on a scale from zero to one.

看第一行。仪器精度这段的关键词得分最高，语义分也不低。第二行扭矩误差那段虽然语义分更高，但在关键词上落后得更多。两门各占一半，仪器精度就以 0.873 比 0.859 的微小优势排在前面。

Look at the first row. The accuracy passage has a perfect keyword score and a fairly high meaning score. The second passage wins on meaning, but it loses more points on words. With half the weight on each mark, the accuracy passage wins by a small margin, 0.873 to 0.859.

为什么各占一半？我试了三种设置，让语义分分别占四分之一、二分之一和四分之三。在开发题上，先看能不能找进前五，再看排位靠不靠前，三个权重都打平了。最后按事先定好的规则取中间值。

Why half? I tried giving the meaning score a quarter, a half and three quarters of the weight. On the development questions, all three tied on finding the passage and on how high it ranked. The rule I set in advance chose half.

再看右边最后两行。这次问的是同样十二个事实，两行都不写标准编号和年份。只把专业术语换成日常说法，关键词检索就从命中十道降到了两道，混合检索从十道降到了九道。这能帮我们看清措辞对这十二个例子的影响。

Now compare the last two rows on the right. I kept the same twelve facts and left out the standard number and year. When I changed technical language to everyday language, keyword hits fell from ten to two. Hybrid went from ten to nine. That’s a useful clue about wording on these twelve examples.

**出处**　closing-v1 corpus, Jieba document frequencies from preprocessing.tokens. B3 test-041, first two retrieved passages, bm25_normalized, dense_normalized and score. closing-v1 calibration.json, Recall@5 then MRR@5. December rankings.csv, 12 facts in four forms. The test set did not determine the weights.

## 11　What the Evidence Gate can filter

**问答备用**　如果问门控凭什么放行，先举五个词中命中一个的例子，再解释两个条件满足一个就够。0.50 要用原始余弦相似度。

门控逐段检查。举个例子，假设这道题有五个参与计算的不同词，某段文字只要包含其中一个，覆盖率就是五分之一，也就是百分之二十。这样就达到了第一道门槛。

The gate looks at each passage separately. Suppose the question has five distinct terms that count towards the check. If the passage contains one of them, that’s one out of five, or twenty percent. That is enough to pass the first test.

如果还有语义得分，就多一种通过方式。原始余弦相似度达到 0.50 也能过。两个条件满足其中一个就行。单独使用 BM25 时，只能看词项覆盖率。

If a meaning score is available, there’s another way through. A raw cosine similarity of 0.50 or more also lets a passage through. Either test is enough. With BM25 alone, only the word test is available.

我在开发题上比较了十二组阈值。后来我把当时保存的检索结果拿出来，保持段落和排序不变，只重跑门控。这样就能看清它删掉了哪些段落，也不用让模型重新写答案。

I tried twelve pairs of thresholds on the development questions. Later, I took the saved search results and ran just the gate again. That way I could see exactly which passages it removed without asking the model to write anything new.

可回答题检索出的三百二十个候选段次全部通过。不可回答题检索出的五十个候选段次也有二十八个通过。前面那两台装置就是个例子。词和数字能对上，只能说明值得看，不能证明这段话回答了用户的问题。

For questions the library could answer, all 320 candidate passages passed. For questions it couldn’t answer, 28 of 50 still passed. The two devices explain why. Seeing the same words and numbers is a useful clue, but it can’t prove the passage answers the question.

**出处**　closing-v1 calibration.json, 12 threshold pairs. Fixed-list replay, item_checks.json, B3 and A2. The saved rankings differed on tests 006 and 069. No new answers were generated.

## 12　First attempts and provisional scores

**问答备用**　被问到评分时先区分 64 道题、141 条带引文的说法和 400 次运行。老师若问客观性，主动讲清同源偏差和本人复核的边界。

我们只读 B3 这一列。第一行问的是前五段里找没找到正确原文，六十四道里有六十一道找到了。第二行问的是整道题答对没有，初评只有五十七道答对。

Let’s read just the B3 column. The first number asks whether the right passage appeared in the top five. It did for sixty-one of sixty-four questions. The next row asks whether the whole answer was correct. Only fifty-seven answers got that preliminary score.

下一行为什么又变成一百四十一？因为一句回答里可以有好几个需要核实的说法。比如拧螺栓，“缓慢施加力矩”是一条，“检查破损”又是一条。初评认为，一百四十一条带引用的说法中有一百四十条能找到支持。

Why does the next row say 141? One answer can make several claims. For the bolt, “apply torque slowly” is one claim. “Check for damage” is another. The initial grading found support for 140 of 141 claims that had citations.

四百次首次运行都参与统计，九次引用失败也包括在内。重试结果另外保存。只有题目、回答、逐条说法、状态以及证据内容和排列顺序全部一样，几次运行才能共用一个评分。

All four hundred first attempts count, including nine citation failures. I recorded the retries separately. Two runs share a grade only if the question, answer, individual claims, status and evidence in the same order all match.

二百四十条记录各对应一次运行，另外五十六条记录覆盖剩余的一百六十次，加起来就是二百九十六条评分。隐藏组名能让评分时少一条提示，但消除不了同一个助手参与出题和评分带来的偏差。我的复核还没有完成，而且我已经看过结果，之后做的是事后自查。

Two hundred and forty records cover one attempt each. Another fifty-six cover the remaining one hundred and sixty. That makes 296 grades. Hiding the group names reduced one clue for the grader. It couldn’t remove the bias of using the same assistant twice. My own review is still pending, and I have already seen the results.

**出处**　measured_results.json, configurations. grading_audit.json, 296 masked records. Frozen snapshot with ordered document, location and text comparisons. 534 claims checked in the record mapping. Nine retries excluded.

## 13　Flash and Pro on the same inputs

**问答备用**　先交代主实验固定使用 Flash。左图只看引文匹配，右图看生成耗时。这里的十二月对比和主实验单独统计。

主实验从头到尾都用 Flash。十二月我又单独问了一个问题。把完全相同的材料给两个模型看，它们能不能找到并引用我想要的那段原文？

The main test used Flash throughout. In December I asked a separate question. If I give two models the same material to read, will they quote the same parts of the standard?

我给两个模型各送了同样的七十份输入。单看其中六十四道有答案的题，Flash 有五十次匹配到目标引文，Pro 是五十六次。

I gave each model the same seventy inputs. On the sixty-four questions with an answer in the documents, Flash matched the target quotation fifty times. Pro matched it fifty-six times.

右边统计的是全部七十份输入。我把生成时间从短到长排好，看中间水平，也就是中位数。Flash 大约需要一点二秒，Pro 大约两秒。

The chart on the right covers all seventy inputs. I sorted the generation times and looked at the middle. Flash took about 1.2 seconds and Pro about two seconds.

这次 Pro 匹配目标引文的次数更多，生成也更慢。还记得同一页的两种装置吗？模型就算把一句话引用得一字不差，仍然可能用错设备。所以要说哪个模型回答得更准，还得检查答案本身。

Pro quoted the target more often and took longer. Remember the two devices on the same page. A model can quote a sentence correctly and still apply it to the wrong device. I would need to check the answers themselves before calling one model more accurate.

**出处**　December paired_result.json, Flash and V4 Pro. Quotation match denominator 64. Generation latency in seconds. Separate from the November experiment.

## 14　Flash alone and the full system

**问答备用**　被问到“为什么不直接用 DeepSeek”时指两根柱子。这里是十二月补充实验，和十一月主实验的 57/64 分开讲。

我想知道，用户已经能直接问 Flash 了，再用我这套系统能多得到什么？十二月，我用两种方式回答同样的六十四道题。这些题所需的信息都能在资料里找到。

I wanted to know what a reader gains by using my system instead of asking Flash directly. In December, I tried both approaches on the same sixty-four questions. I knew the documents contained the information needed to answer them.

直接问 Flash 时，我没给它标准文档，也没要求它引用原文。按初评，它完整答对了六道。用完整系统时，用户收到了五十五条回答，其中五十二条答全了问题要求的内容。再逐条核对引文，其中四十八条的每个说法都能得到支持。

When I asked Flash directly, I gave it no documents and didn’t ask for citations. It answered six questions completely. With my full system, fifty-five answers reached the reader. Fifty-two covered everything the question asked for. In forty-eight of those, the citations supported every claim.

我还在同一个资料库里另出了三十二道题。初评里，直接问模型答全三道，完整系统答全二十八道。这两组比较中完整系统表现都更好。不过，提示词和校验流程也变了，所以不能把全部差距都算成检索的作用。同一个 AI 助手参与了出题和初评，我还需要亲自复核。

I also tried thirty-two new questions from the same library. The initial scores were three complete answers and twenty-eight. Both comparisons favour the full system here. The prompts and checks changed too, so I can’t give all the credit to search alone. The same AI assistant drafted the questions and graded the answers. I still need to review those scores.

**出处**　December Flash supplement, pp. 1–2. E1 and E4–5, tables/breakdown.csv, all rows. B3 minus D0, tables/paired.csv, strict_complete. Scores remain provisional.

## 15　Which checks changed the outcome?

**问答备用**　只讲十二月这轮。先看左表的“找到”和“答全”，再看关掉两道检查各发生了什么。

这里单看十二月的测试。左表两列数字，一列问“原文找到了吗”，另一列问“用户拿到完整答案了吗”。以混合检索为例，六十四道题里，找到了六十一道，完整答对了五十二道。

This page is about the December test. First, look at the two columns of numbers on the left. One asks, “Did we find the passage?” The other asks, “Did the reader get a complete answer?” With Hybrid, those numbers are sixty-one and fifty-two out of sixty-four.

再看右边两道检查。取消年份检查后，有四道题把其他年份的材料交给了 Flash，但模型仍然都拒答了。取消证据门控后，模型调用从六十八次增加到七十二次。

Now look at the two checks on the right. Without the year check, Flash received material from another year on four questions. It still declined all four. Without the Evidence Gate, calls rose from sixty-eight to seventy-two.

答全数为什么从五十二变成了五十一？我核对了这六十四道可答题真正交给 Flash 的输入。门控开着和关着，两边的输入完全一样。既然模型读到的内容相同，就不能拿相差的这一题证明门控让它答得更准。

Why did the complete answers change from fifty-two to fifty-one? I checked what Flash actually received on the sixty-four answerable questions. The inputs matched exactly with the gate on and off. If the model reads the same text both times, that one different answer can’t show that the gate helped.

**出处**　December Flash supplement, p. 2. E1–2, tables/breakdown.csv and tables/mechanisms.csv. The 68 specified requests include four absent editions.

## 16　Can related text answer the question?

**问答备用**　先解释干扰段。实验直接给模型指定材料，门控另外计算。把“模型主动拒答”和“界面暂缓展示”分开。

假设我给模型一段讲另一种设备的文字。数字虽然对得上，却不能用来回答这道题。这种看起来很像答案、实际不适用的段落，我叫它干扰段。程序能识别出来吗？

Suppose I give the model a paragraph about the wrong device. It mentions the right number, but it can’t answer my question. I call that a distractor. Would the program notice?

我选了八道题，每题试三种情况。第一次只给正确段落，第二次正确段和干扰段都给，第三次只给干扰段。材料直接交给模型，门控会怎么判断，我另外测。

For each of eight questions, I gave Flash the right passage alone, then both passages, then the distractor alone. I sent the passages directly to the model and tested the gate separately.

只给干扰段时，八段里有七段按门控规则都能过。可 Flash 看过材料后，八题全部拒答了。这一次，判断证据不足的是模型自己。

With only the distractor, the gate would have let seven of the eight passages through. Yet Flash declined all eight questions. In this test the model itself decided there wasn’t enough evidence.

另外两行各有一次暂缓展示，碰巧都是同一道六百毫米的问题。两份草稿都保留了正确的数值边界，但展示检查拦住了它们。用户两次都没拿到答案，所以两次都记零分。

The other two rows each show one answer on hold. Both concern the same question about six hundred millimetres. Both drafts kept the right limit. The display check stopped them, so the reader received neither answer. I scored both as zero.

**出处**　December Flash supplement, p. 3. E6, tables/fixed_evidence.csv. Diagnostic d01 and TB/T 2180–2018, PDF file p. 8, clauses 4.10.5 and 4.10.11.2.

## 17　How stable is the comparison?

**问答备用**　如果老师问结果会不会碰巧，先看五轮重复，再说逐份去掉文档对应题目的检查。不能用重复实验替代人工复核。

把问题再问一次，结果会变吗？我选了二十道题，保持输入不变，每题一共问五轮。横着看下面一行，每轮都是同样十八道答全，同样两道暂缓展示。尽管得分没变，具体措辞还是会变。

Could I get a different result just by asking again? I chose twenty questions, kept the inputs the same, and ran each one five times. Read across the bottom row. The full system answered the same eighteen completely each time. The same two answers stayed on hold. The wording still changed.

我还想知道，会不会恰好有一份文档特别有利于我的系统，把差距拉大了？我每次在统计时去掉一份文档对应的题目，重新算一遍差距，检索库本身保持不变。五次算出来的差距都在大约七十到七十八个百分点之间。

I also asked whether a single document explained most of the difference between the two systems. I left out the questions from one document at a time and calculated the gap again. The library itself stayed the same. The gap stayed between about seventy and seventy-eight percentage points.

下方的区间还考察了一件事。如果抽到的题组不同，有些题组占比高一些，有些低一些，两套系统的差距会波动多少？它回答不了最初评分是否公正。这个问题还得靠另外的复核。

The interval at the bottom asks how much the gap might move if different groups of questions counted more or less. It can’t tell us whether the original grading was fair. That still takes a separate review.

**出处**　December Flash supplement, pp. 1 and 3. E3, tables/repeat.csv. Post-hoc question exclusions, tables/robustness.json. The paired bootstrap uses 36 groups and 2,000 draws with seed 3801.
