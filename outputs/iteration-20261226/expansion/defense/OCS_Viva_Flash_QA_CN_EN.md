# Viva · 36 道双语答辩题

页码对应 [Flash 版 Viva](OCS_Viva_Flash_EN.pdf)。先说结论，再给一个分母，最后讲清限制。可用第 26–36 题单独练习十二月补充实验。语义正确性均为初评。说到本人工作或复核进度时，请按真实记录作答。

## 系统和贡献

### 01　这个项目交付了什么？ · 第 4–7 页

**What did you build, and who is it for?**

A reader can ask a Chinese standards question, choose an edition and inspect a cited passage in the original file. The tool also explains why a request stopped. It supports document study. The person responsible for an engineering decision must establish the applicable requirements separately.

读者可以问中文标准问题、选年版、点回原件，也能看出系统为什么停下。用途是查资料、学标准，工程适用性和认证仍须另行核实。

### 02　为什么不直接问 DeepSeek，或者直接微调？ · 第 7、16 页

**Why use retrieval instead of relying on model memory or fine-tuning?**

A reader needs a checkable edition and location. The December direct comparison gave six complete answers versus fifty-two with the full system on 64 answerable questions. The scores are provisional. Updating an index is practical when documents change. I have no fine-tuning baseline.

读者要核对年版和出处。十二月同题初评中，直接问 Flash 答全 6 道，完整系统 52 道。标准变动时可以更新索引。这里没有与微调作性能对照。

### 03　创新在哪里？ · 第 7、15、18 页

**Which part is your engineering contribution?**

BM25, vector search and RAG are established methods. The distinctive work here is making the edition, retrieved evidence, gate decision, quoted claim and source page inspectable together. Controlled variants locate the point of failure. The length-versus-mass pair shows why a relevant citation can still answer the wrong question.

基础算法已有。工程贡献在于把版本、候选、门控、回答主张和原件位置关联起来，并设计可以定位失败环节的对照。长度和质量的例子说明，相关证据也会支持一个答非所问的句子。

## 实际操作

### 04　具体有哪些工作是你本人完成的？ · 第 9 页

**What did you personally implement and verify?**

The repository records software assistance with development, benchmark construction, preliminary assessment and drafting. I distinguish those records from my own decisions, tests and source checks. I can demonstrate the pipeline, explain why a trace failed and identify the work that still needs my verification.

按真实经历回答。先讲自己能现场复现的一次查询或一次设计选择，再明确工具参与了哪些环节。本人未做完逐条复核时要报真实进度。此回答不能替代你本人对提交内容和使用辅助工具情况的核准。

### 05　如何证明系统记住了上下文？ · 第 5 页

**What happens if a follow-up mentions “that standard”?**

If two standards are still possible, the system asks the reader to choose. The selection supplies the missing scope. Search can still stop for insufficient evidence. Clearing the session removes those choices. I can reproduce all three transitions locally without generation.

先提两个标准，再问“那该标准的最小长度呢”。选择 TB/T 2073–2020 后，范围确定，但没有候选留下。清空对话再追问就没有原先的选项。三步能分清记忆、澄清和证据不足。

### 06　PDF 的页和引文怎样对应？ · 第 5、7 页

**How can you trace a quote back to the file?**

Each chunk records a document identity and a file page or Word paragraph or table row. The reader checks the source fingerprint before previewing it. For PDFs the displayed number counts physical file pages. A printed clause number and a file page answer different questions.

切块存文档身份和位置。打开原件前校验指纹。PDF 按文件实际页序定位，Word 按段落或表行。条款号和文件页码用途不同，不能把印刷页码直接冒充 PDF 页序。

## 评价可信度

### 07　同一个助手出题又打分，怎么证明客观？ · 第 9 页

**Can the scoring be called independent?**

No. Masking configuration names reduces one source of preference, but a mistaken reference can affect the item and its grade. The rank counts are reproducible against fixed targets. Semantic grades remain provisional. Student verification is pending. Even a complete check by one student cannot establish inter-rater agreement.

不能称独立。隐藏配置名只能降低一类偏好，错误参考答案可能同时污染出题和评分。检索命中能按冻结目标复算，但目标本身也要复核。本人事后核验能纠错，仍不能得出多人一致性。

### 08　400 次为什么只评了 296 条？ · 第 9 页

**Did you remove 104 outcomes?**

All 400 first attempts remain. The 240 single records each cover one slot. Another 56 records cover 160 slots. Reuse requires the same frozen question, answer, claims, status and ordered evidence with exact locations and text. Each decision maps back to all corresponding slots. Matching answer strings alone would be insufficient.

统计仍用 400 次。240 条各对应一次，另 56 条对应 160 次。只有题目快照、回答、主张、状态、来源顺序、位置和内容都相同时才共用判定。判完再按原映射还原，不能只按回答文本合并。

### 09　100 道题够吗？ · 第 8、12、16 页

**What can you generalise from this sample?**

The twenty development questions and eighty test questions allow a controlled comparison within this collection. All 64 answerable test items have a known scope, and 39 come from two files. A later set reached eight other indexed documents. That broadens coverage, but we still need independently written questions and a different library.

足以在当前资料库做受控比较。主测 64 道可答题都有范围，其中 39 道集中于两份文件。新题拓展到另八份已入库文件，仍然需要其他人出题和不同的资料库。

## 受控实验

### 10　如何避免调参偷看测试集？ · 第 22 页

**How were the settings fixed?**

Only development questions selected the settings. All three weights tied on Recall@5 and MRR@5. The declared tie rule selected 0.50. Twelve threshold pairs were assessed using 152 passage labels. I froze the main test first. Diagnostics designed after seeing failures remain separate.

三个权重在开发集的 Recall@5 和 MRR@5 并列，按预定规则取 0.50。152 个段落标签用于比较 12 组门槛。主实验先冻结，观察失败后增加的诊断单列。

### 11　这五组究竟公平在哪里？ · 第 8、14 页

**What exactly changes in A1 and A2?**

All arms receive the same questions. A1 keeps family filtering and removes edition checks. A2 bypasses only the retrieval gate and retains prompting, citation checks and error handling. A live service can return different text for the same input. Equal settings do not guarantee identical generations.

A1 仍限同系列，关年份、缺版和版本歧义相关检查。A2 只绕过门控。比较尽量固定输入和条件，但线上生成仍有波动。因此对照设计和每一次观测的因果归属需要分开。

### 12　为什么保留九次失败？ · 第 24 页

**Why retain all nine failed attempts?**

Replacing them with retries would change the service policy being measured. The primary result concerns the first request. Nine citation failures are retained, with recovery attempts logged separately. For case 059 a later Flash draft contained a five-character quotation. The original rejected text was not retained, so I cannot assign that cause to the November failures.

用户第一次看到什么就统计什么。重试是另一种服务策略。059 的原始拒收草稿没留下，后来 Flash 的五字符短引文只能说明一种可复现原因，不能反推 11 月的五组全是同因。

## 检索和不确定性

### 13　为什么用分组 bootstrap？ · 第 11、30 页

**Why resample groups rather than individual questions?**

Some questions are follow-ups or concern related facts. Sampling them separately would ignore that dependence. Each replicate resamples the same group IDs for both arms and recomputes the pooled difference. There were fifty test groups and two thousand replicates with seed 3801. The intervals describe sampling variation within this benchmark.

关联追问和同一事实不能当完全独立样本。每轮两组抽同样的问题组，按抽取次数重算总分子和总分母之差。50 个测试组、2,000 次、种子 3801。区间没有包含评分偏差和模型波动。

### 14　Hybrid 为什么不总能赢？ · 第 11、22 页

**Why did Hybrid miss a target BM25 retrieved?**

A weighted sum can move a strong exact match below fifth place if its semantic score is lower. Hybrid gained twelve hits over Dense but lost one against BM25. In case 008 it missed the designated passage while two other passages supported the answer. A narrow target can penalise a useful result.

融合分数会重排候选，原来排在前五的关键词匹配段可能落到第六以后。008 题指定第 6 页，但其他两处证据也可能把安装方式和测量对象讲清，所以单一目标会漏记可用答案。

### 15　48 条改写查询里 Hybrid 和 Dense 谁更好？ · 第 12 页

**Why does one system lead in hit rate and the other in MRR?**

Hybrid found 41 designated targets in 48 queries. Dense found 36 but had a higher mean reciprocal rank, 0.597 versus 0.590. A first-place hit earns one, while a fifth-place hit earns one fifth. The preferred measure depends on whether the user reads several candidates or only the first one.

命中率只问前五有没有，MRR 还奖励排得靠前。Hybrid 找到更多目标，Dense 的平均倒数排名略高。若用户只看第一条，与模型能读五段时，重视的指标就不同。

## 版本检查

### 16　把 12 个事实改写成 48 种问法会改变主结论吗？ · 第 12 页

**Was the new set designed to overturn the primary result?**

The primary result stays exactly as reported. The later diagnostic crossed terminology and identifier availability for twelve selected facts. Its questions and target rules were locked before the new calls. A later check found alternative evidence for one fact. Crediting it would add two BM25 hits and one Hybrid hit. I keep that as a sensitivity result.

主结果一项未改。补充实验是看到主测都有限定范围之后提出的新问题，额外锁定目标再调用。F01 若放宽位置，BM25 多 2 个、Hybrid 多 1 个、Dense 不变，只列敏感性分析，不改主口径。

### 17　两个 0/68 能说明版本过滤没用吗？ · 第 13 页

**How should we interpret two zero error rates?**

There was no observed difference in final wrong-edition answers. The four absent editions did stop earlier with checking on. No two searchable full editions of the same family competed in the main experiment. That missing condition limits the inference.

能说没观察到错版作答率差异。四道缺版题开启检查后更早停止。真实双版本竞争没有测到，既不能据此证明完全有效，也不能判定没有用。

### 18　13/16 对 16/16 是什么？ · 第 13 页

**Is the separate edition experiment a full question-answering test?**

It tests top-one BM25 clause lookup on selected excerpts from two families. With identifiers included the count changed from thirteen to sixteen. With only clause numbers and text it changed from eight to sixteen. Ties and input order matter. No model generated answers in that comparison.

它测的是节选条款能否排到第一。带编号时 13 到 16，仅条款号和正文时 8 到 16，都以 16 为分母。平分与输入顺序会影响结果。它不代表完整版本库上的生成错版率。

## 证据与门控

### 19　门控究竟挡住了什么？ · 第 14、25 页

**Can you credit the gate for the two model refusals?**

No. The gate removed 22 of 50 candidate occurrences on unanswerable items in the main study. Four questions avoided a generation call. In the separate fixed-passage check all eight candidates passed. Two refusals came from the model and two holds came from the later display checks.

主实验删掉 22 段次，省了 4 次生成。另做的四对固定段落例子全部过门控。后续两次是模型拒答，两份草稿是展示检查暂缓。

### 20　十一月 A2 多答全一道，能归因于关门控吗？ · 第 14、28 页

**Can you attribute the extra correct answer in A2 to bypassing the gate?**

No. Sixty-seven B3 and A2 pairs had matching reconstructed model inputs. Twenty-seven displayed strings differed. All three changes in complete credit occurred within those matched inputs. Backend variation is possible, but the logs do not establish a specific provider-side cause.

67 对重建输入相同，27 对展示文本不同。完整正确变化的 004、007、012 都在同输入组中。温度零不保证服务逐字稳定，日志无法证实具体后台原因，不能把净差一题算成门控的效果。

### 21　为什么引用支持 140/141，但完整正确只有 57/64？ · 第 21、23 页

**How can high citation support coexist with incomplete answers?**

Support asks whether a displayed claim is backed by its quotation. Correctness requires every necessary fact. Omitting a required condition creates an incomplete answer without a false quoted claim. Some validation failures display no claim at all, so they lower answer correctness without adding an unsupported sentence.

一句话有证据，不代表整题都答全。漏条件可能造成正确率下降，却没有多出错误断言。引文失败时甚至一条主张也展示不出来。两项分母不能互换。

## 演示和风险

### 22　严格检查是否越多越好？ · 第 18 页

**What is the cost of being conservative?**

The display replay includes 62 outputs from answerable questions and two partial responses to ambiguous questions. The revised screen held 11 of the first group and one of the second. Nine held outputs had provisional full credit. Some original symbols were corrupted during extraction. The reader can inspect the original before using the value. A new evaluation should measure both unnecessary holds and erroneous releases.

007 和 059 引用失败，没有可回放答案。079 和 080 是不可答题的部分回答。暂缓 12 条中有 9 条原先初评正确，不能直接视为误拦。要回到原页人工复核，并另做未参与开发的样本，测漏放和误拦。

### 23　遇到向量接口不可用或收费变化怎么办？ · 第 26 页

**How does the system behave when a provider is unavailable?**

Local BM25 and original-file inspection remain available. I can explicitly use that mode, or replay a clearly labelled stored response. In an experiment, a failed request stays attached to its configuration. Silently switching to another retriever would invalidate the comparison.

演示时明确切到本地 BM25、关闭生成，或使用带标签的回放。正式实验保留原组失败，不偷偷换检索方式。换向量模型需重建匹配的向量库，另开实验版本。

### 24　版权、隐私、安全和环境怎么考虑？ · 第 19、26 页

**How do you control external processing and environmental cost?**

Local lookup avoids transmitting the question. Vector retrieval sends the query to the embedding service. Generation uses only passages cleared for that use. The software package excludes credentials, the index and protected sources. Avoiding requests reduces remote activity, but the project measured no carbon or energy saving.

检索方式决定哪些信息出机。在线向量服务会收到问题，生成服务只应收到获准的候选段。软件包剔除密钥、受限库和原文。减少请求能减少远程处理，但没有实测能耗，不能报减碳百分比。

## 完整系统的收益

### 25　如果再做一次，你最先改什么？ · 第 19 页

**What would you change before another experiment?**

I would collect questions from readers who did not design the system. I would check whether the rubric asks for more than the question, mark alternative valid passages and obtain permitted competing editions. I would preserve rejected drafts only under a clear retention policy. These changes would make the conclusions easier to interpret.

先解决评估能不能真实反映用户需求。让未参与开发的人出题，先核题面与必答点、标多个可接受出处，再补获准双版。只有在明确保存权限和期限后才保留被拒草稿。

### 26　为什么同一个 Flash 的差距这么大？ · 第 16 页

**Why are the two Flash results so different?**

The direct system saw the question and earlier user turns. It could decline without citing a document. The complete system also selected an edition, retrieved passages, requested evidence and checked the draft. The difference estimates the combined change. A separate experiment with a fixed prompt and controlled passages would be needed to isolate retrieval.

左边只有问题和上文，右边还查年版、找原文、要求引文、检查草稿。能说的是两套完整做法有差异。单独测检索贡献还要固定提示和其他检查。

### 27　55、52、48 到底分别数什么？ · 第 16 页

**How do 55, 52 and 48 fit together?**

Of 64 answerable questions, 55 produced visible answers. Three missed required content. That leaves 52 complete answers. Four of those lacked support for at least one claim, leaving 48 that passed both tests. The other nine were withheld before display. Each number refers to questions.

用 64 做分母。9 份草稿没展示，展示的 55 份里有 3 份没答全。剩下 52 份里又有 4 份至少一句缺少引文支持，所以两关都过的是 48 道。

## 看懂同题对照

### 28　能现场举一个系统确实帮上忙的例子吗？ · 第 16 页

**Can you demonstrate a useful answer?**

In case 003 both answers mention slow loading. The direct answer adds a holding time absent from the definition. The system links the loading method and the inspection criteria to separate phrases on file page six. I can open the original and check both. The definition alone cannot settle requirements elsewhere.

点开同题对照 003。两边都说缓慢施力，直接回答还加了保持时间。翻到文件第 6 页看定义，系统把施力方法和检查项目分别引出。只说这段定义没有规定保持时间，不推断整份标准。

### 29　744、692、400 三个数如何对应？ · 第 16、28–30 页

**Why report 744 slots, 692 generations and 400 earlier attempts?**

November had 80 questions and five configurations. December added 480 first slots on the same questions, 160 additional repeats, 80 slots on new questions and 24 evidence probes. Local decisions stopped 52 before generation. That left 692 Flash requests. The 120 vector requests are counted separately.

十一月主实验 80 乘 5。十二月新增 480 加 160 加 80 加 24，共 744 个位置。52 次本地停止，剩下 692 次才问 Flash。120 次向量请求单列。重复运行不增加独立题量。

### 30　Evidence Gate 到底查什么？ · 第 7、22、29 页

**What does the Evidence Gate actually check?**

It screens for relevance. A passage survives with at least 20 percent coverage of distinct filtered query terms or raw cosine similarity of at least 0.50. Either signal can come from an irrelevant neighbour. After retrieval, I still need to compare the target device, quantity, unit and condition with the source.

它先筛可能相关的段落。去掉标准号和停用词后看词项覆盖率，达到 0.20，或者原始余弦达到 0.50，就能通过。只碰到关键词也可能过关，最后还得逐项核对对象、数值、单位和条件。

## 成本和适用范围

### 31　做了这么多实验，费用怎么才一元左右？ · 第 26、30 页

**How can hundreds of model calls cost so little?**

Billing depends on tokens and cache use. This batch had 525,678 cached input tokens, 476,876 uncached input tokens and 94,676 output tokens. At the recorded weekend rates the Flash estimate is 0.866 yuan. It excludes embeddings and other runs. Request receipts and model names establish what ran.

看回执、模型名和 token。缓存命中约 52.6 万，未命中约 47.7 万，输出约 9.5 万。按当时周末单价，这批生成估算 0.866 元。向量和历史批次另计，不能靠余额大小论证质量。

### 32　十一月 57 道，十二月 52 道，是改差了吗？ · 第 16、18 页

**Did the revision lose five correct answers?**

The two numbers come from different runs. The display rules changed, the provider may vary and the earlier study did not retain every rejected draft. To test the rule alone I would apply both versions to exactly the same saved draft, then check releases and holds against the original.

两轮题目相同，但展示检查不同，服务返回也会变。原实验还没有留全失败草稿。想单独评规则，就让同一份草稿过新旧两套检查，再翻原件判定放行和误拦。

### 33　新增题是否能证明系统能处理陌生标准？ · 第 16、30 页

**Are the new questions an external validation?**

No. The 32 new answerable items draw on eight indexed documents that supplied no answerable target in the original splits. The direct system scored 3/32 and the complete system 28/32. New facts widen the comparison, but the library and question author are shared. Eight additional non-answerable cases have a separate denominator.

新增题换到原开发集和测试集都没有可答目标的八份文档。32 道可答题里，直接回答 3 道答全，系统 28 道。还有 8 道不可答题另算。库和出题来源没变，不能声称外部验证。

## 反例与稳健性

### 34　如果你给系统打分过于宽松呢？ · 第 16、30 页

**How sensitive is the result to the scoring rule?**

I tried a deliberately uneven rule. The direct system gets credit for some partial or overextended answers, while the complete system needs every claim supported. This gives 27 versus 48 out of 64. Omitting one document’s questions at a time left a strict difference of 69.8 to 78.3 percentage points. Neither check measures human disagreement.

放宽对直接回答的判定，同时给系统加上逐条引文支持要求，变成 27 对 48。每次去掉一份原文对应的题，原口径差值在 69.8 到 78.3 个百分点之间。两项都是事后敏感性分析，不能替代人的判断。

### 35　重复五次有什么用？ · 第 30 页

**What did the five rounds tell you?**

The first round and four repeats cover the same twenty questions. The complete system consistently answered eighteen fully and withheld the same two. Direct scores were two, three, three, three and two. This describes run-to-run variation on these inputs. The effective question count stays at twenty.

20 道题的首轮加四轮重复。系统始终答全同样的 18 道，暂缓同样的 2 道。直接回答依次答全 2、3、3、3、2 道。用于观察波动，样本仍是 20 道。

### 36　只给干扰段落，模型也会答吗？ · 第 29 页

**What happened when only a distractor was supplied?**

The probe sent assigned passages directly to Flash. Seven of eight distractors would have passed the gate, yet Flash declined all eight. With a target alone or mixed with a distractor, seven answers in each set were complete. The same boundary case was withheld twice. The gate, model and display rule need separate checks.

干扰测试把指定段落直接送进模型，再单独算门控。八段里有七段本会通过，模型却八次都拒答。只给目标或混入干扰，各答全七道，同一道边界题两次都被暂缓。三个环节要分开分析。

## 限时练习

先用英语给 15 秒结论。再用 3–5 分钟回答每组追问，最后用屏幕或原文核实一项。

| 轮次 | 题号 | 追问 |
|---|---|---|
| 实际操作 | 01、05、06、23、28 | 离线展示 003，指出第 6 页上支持两个事实的短句。 |
| 评分可信度 | 07、08、10、12、13 | 画出 400 次与 296 条的映射，说明什么情况下不能共用判定。 |
| 研究问题 | 14、16、17、19、22 | 用 050 和长度质量题解释三种检查各自会漏掉什么。 |
| Flash 质询 | 26、27、29、32、34 | 解释一次系统对照的差值和一次事后敏感性分析。 |

[补充实验](../report/Flash_Supplement_EN.pdf) · [中文速查](../report/Flash_Defense_CN.pdf) · [英文论文](../completion/OCS_Final_Report_Flash_EN.pdf)
