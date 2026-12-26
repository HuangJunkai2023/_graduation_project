# Viva 双语问答与追问

先用一句话回答，再给一个分母或案例。被追问时才翻备答。下列页码对应 [Viva PDF](OCS_Viva_EN.pdf)，中期五分钟文件另有[30 道中文问答](../../midterm-2027-01-04/training/中文问答30题.md)。涉及评分的数字限于当前初评。若已经开始本人复核，请按当天记录说明进度。

## 系统与个人掌握

### 01　这个项目交付了什么？ · 第 4–7 页

**What did you build, and who is it for?**

A reader can ask a Chinese standards question, choose an edition and inspect a cited passage in the original file. The tool also explains why a request stopped. It supports document study. The person responsible for an engineering decision must establish the applicable requirements separately.

读者可以问中文标准问题、选年版、点回原件，也能看出系统为什么停下。用途是查资料、学标准，工程适用性和认证仍须另行核实。

### 02　为什么不直接问 DeepSeek，或者直接微调？ · 第 7 页

**Why use retrieval instead of relying on model memory or fine-tuning?**

The reader needs a checkable edition and location. Updating a local index is practical when documents change. Fine-tuning might improve style or behaviour, but it would not by itself supply a verifiable citation. This experiment did not compare RAG with fine-tuning, so I make no performance claim about it.

年版和出处必须可查，补一份新标准也应当能直接更新索引。微调可以研究，但不会自动给出可核验引文。没有做微调对照，因此不能宣称性能优于微调。

### 03　创新在哪里？ · 第 7、15、17 页

**Which part is your engineering contribution?**

BM25, vector search and RAG are established methods. The distinctive work here is making the edition, retrieved evidence, gate decision, quoted claim and source page inspectable together. Controlled variants locate the point of failure. The length-versus-mass pair shows why a relevant citation can still answer the wrong question.

基础算法已有。工程贡献在于把版本、候选、门控、回答主张和原件位置关联起来，并设计可以定位失败环节的对照。长度和质量的例子说明，相关证据也会支持一个答非所问的句子。

### 04　具体有哪些工作是你本人完成的？

**What did you personally implement and verify?**

The repository records software assistance with development, benchmark construction, preliminary assessment and drafting. I distinguish those records from my own decisions, tests and source checks. I can demonstrate the pipeline, explain why a trace failed and identify the work that still needs my verification.

按真实经历回答。先讲自己能现场复现的一次查询或一次设计选择，再明确工具参与了哪些环节。本人未做完逐条复核时要报真实进度。此回答不能替代你本人对提交内容和使用辅助工具情况的核准。

### 05　如何证明系统记住了上下文？ · 第 5 页

**What happens if a follow-up mentions “that standard”?**

If two standards are still possible, the system asks the reader to choose. The selection supplies the missing scope. Search can still stop for insufficient evidence. Clearing the session removes those choices. I can reproduce all three transitions locally without generation.

先提两个标准，再问“那该标准的最小长度呢”。选择 TB/T 2073–2020 后，范围确定，但没有候选留下。清空对话再追问就没有原先的选项。三步能分清记忆、澄清和证据不足。

### 06　PDF 的页和引文怎样对应？

**How can you trace a quote back to the file?**

Each chunk records a document identity and a file page or Word paragraph or table row. The reader checks the source fingerprint before previewing it. For PDFs the displayed number counts physical file pages. A printed clause number and a file page answer different questions.

切块存文档身份和位置。打开原件前校验指纹。PDF 按文件实际页序定位，Word 按段落或表行。条款号和文件页码用途不同，不能把印刷页码直接冒充 PDF 页序。

## 研究设计与评价可信度

### 07　同一个助手出题又打分，怎么证明客观？ · 第 9 页

**Can the scoring be called independent?**

No. Masking configuration names reduces one source of preference, but a mistaken reference can affect the item and its grade. The rank counts are reproducible against fixed targets. Semantic grades remain provisional. The separate student review checks sources and claims, and it cannot establish inter-rater agreement.

不能称独立。隐藏配置名只能降低一类偏好，错误参考答案可能同时污染出题和评分。检索命中能按冻结目标复算，但目标本身也要复核。本人事后核验能纠错，仍不能得出多人一致性。

### 08　400 次为什么只评了 296 条？ · 第 9 页

**Did you remove 104 outcomes?**

All 400 first attempts remain. The 240 single records each cover one slot. Another 56 records cover 160 slots. Reuse requires the same frozen question, answer, claims, status and ordered evidence with exact locations and text. Each decision maps back to all corresponding slots. Matching answer strings alone would be insufficient.

统计仍用 400 次。240 条各对应一次，另 56 条对应 160 次。只有题目快照、回答、主张、状态、来源顺序、位置和内容都相同时才共用判定。判完再按原映射还原，不能只按回答文本合并。

### 09　100 道题够吗？ · 第 8、12 页

**What can you generalise from this sample?**

There are twenty development and eighty test questions. All sixty-four answerable test items have a known scope. Thirty-nine draw on just two files. This supports a controlled comparison within the collection. It cannot estimate performance for all railway staff or unseen standards. The twelve-fact diagnostic also has a narrow sampling frame.

适合做本库受控对照。主测可答题都知道标准和版本，39/64 集中于两份文件，不能当作行业总体。补充实验也只有 12 个选定事实。下一步需要未参与规则设计的读者和跨文件新问题。

### 10　如何避免调参偷看测试集？ · 第 21 页

**How were the settings fixed?**

The development set selected the weight and gate settings. The first test used frozen inputs, code and model settings. Later fixes were motivated by observed failures, so I replayed them separately. I would need a fresh test population to estimate performance of the revised rules.

原实验只用开发集选参数。见到失败后才做的程序改动，另存回放；若要验证新规则的泛化效果，要另设未参与规则设计的测试集。

### 11　这五组究竟公平在哪里？ · 第 8、14 页

**What exactly changes in A1 and A2?**

All arms receive the same questions. A1 keeps family filtering and removes edition checks. A2 bypasses only the retrieval gate and retains prompting, citation checks and error handling. A live service can return different text for the same input. Equal settings do not guarantee identical generations.

A1 仍限同系列，关年份、缺版和版本歧义相关检查。A2 只绕过门控。比较尽量固定输入和条件，但线上生成仍有波动。因此对照设计和每一次观测的因果归属需要分开。

### 12　为什么保留九次失败？ · 第 23 页

**Would the result improve if you replaced unsuccessful attempts?**

That would estimate a different service policy. The primary result concerns the first request. Nine citation failures are retained, with recovery attempts logged separately. For case 059 a later Flash draft contained a five-character quotation. The original rejected text was not retained, so I cannot assign that cause to the November failures.

用户第一次看到什么就统计什么。重试是另一种服务策略。059 的原始拒收草稿没留下，后来 Flash 的五字符短引文只能说明一种可复现原因，不能反推 11 月的五组全是同因。

### 13　为什么用分组 bootstrap？ · 第 11 页

**Why resample groups rather than individual questions?**

Some questions are follow-ups or concern related facts. Sampling them separately would ignore that dependence. Each replicate resamples the same group IDs for both arms and recomputes the pooled difference. There were fifty test groups and two thousand replicates with seed 3801. The intervals describe sampling variation within this benchmark.

关联追问和同一事实不能当完全独立样本。每轮两组抽同样的问题组，按抽取次数重算总分子和总分母之差。50 个测试组、2,000 次、种子 3801。区间没有包含评分偏差和模型波动。

## 如何解释三个研究结果

### 14　Hybrid 为什么不总能赢？ · 第 11、21 页

**Why did Hybrid miss a target BM25 retrieved?**

A weighted sum can move a strong exact match below fifth place if its semantic score is lower. Hybrid gained twelve hits over Dense but lost one against BM25. In case 008 it missed the designated passage while two other passages supported the answer. A narrow target can penalise a useful result.

融合分数会重排候选，原来排在前五的关键词匹配段可能落到第六以后。008 题指定第 6 页，但其他两处证据也可能把安装方式和测量对象讲清，所以单一目标会漏记可用答案。

### 15　Hybrid 和 Dense 在新实验中谁更好？ · 第 12 页

**Why does one system lead in hit rate and the other in MRR?**

Hybrid found 41 designated targets in 48 queries. Dense found 36 but had a higher mean reciprocal rank, 0.597 versus 0.590. A first-place hit earns one, while a fifth-place hit earns one fifth. The preferred measure depends on whether the user reads several candidates or only the first one.

命中率只问前五有没有，MRR 还奖励排得靠前。Hybrid 找到更多目标，Dense 的平均倒数排名略高。若用户只看第一条，与模型能读五段时，重视的指标就不同。

### 16　补充 48 题是不是用来挽救不理想的结论？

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

### 19　门控究竟挡住了什么？ · 第 14、24 页

**Can you credit the gate for the two model refusals?**

No. The gate removed 22 of 50 candidate occurrences on unanswerable items in the main study. Four questions avoided a generation call. In the separate fixed-passage check all eight candidates passed. Two refusals came from the model and two holds came from the later display checks.

不能。主实验删掉的是 22 段次，4 题不再调用生成。补充实验的八个单段例子全通过门控，随后两次由模型拒答，另外两份草稿由展示检查暂缓。

### 20　温度设为零，为何仍有差异？ · 第 14 页

**Can you attribute the extra correct answer in A2 to bypassing the gate?**

No. Sixty-seven B3 and A2 pairs had matching reconstructed model inputs. Twenty-seven displayed strings differed. All three changes in complete credit occurred within those matched inputs. Backend variation is possible, but the logs do not establish a specific provider-side cause.

67 对重建输入相同，27 对展示文本不同。完整正确变化的 004、007、012 都在同输入组中。温度零不保证服务逐字稳定，日志无法证实具体后台原因，不能把净差一题算成门控的效果。

### 21　为什么引用支持 140/141，但完整正确只有 57/64？ · 第 20、22 页

**How can high citation support coexist with incomplete answers?**

Support asks whether a displayed claim is backed by its quotation. Correctness requires every necessary fact. Omitting a required condition creates an incomplete answer without a false quoted claim. Some validation failures display no claim at all, so they lower answer correctness without adding an unsupported sentence.

一句话有证据，不代表整题都答全。漏条件可能造成正确率下降，却没有多出错误断言。引文失败时甚至一条主张也展示不出来。两项分母不能互换。

### 22　严格检查是否越多越好？ · 第 17 页

**What is the cost of being conservative?**

The display replay includes 62 outputs from answerable questions and two partial responses to ambiguous questions. The revised screen held 11 of the first group and one of the second. Nine held outputs had provisional full credit. Some original symbols were corrupted during extraction. The reader can inspect the original before using the value. A new evaluation should measure both unnecessary holds and erroneous releases.

007 和 059 引用失败，没有可回放答案。079 和 080 是不可答题的部分回答。暂缓 12 条中有 9 条原先初评正确，不能直接视为误拦。要回到原页人工复核，并另做未参与开发的样本，测漏放和误拦。

### 23　遇到向量接口不可用或收费变化怎么办？ · 第 25 页

**How does the system behave when a provider is unavailable?**

Local BM25 and original-file inspection remain available. I can explicitly use that mode, or replay a clearly labelled stored response. In an experiment, a failed request stays attached to its configuration. Silently switching to another retriever would invalidate the comparison.

演示时明确切到本地 BM25、关闭生成，或使用带标签的回放。正式实验保留原组失败，不偷偷换检索方式。换向量模型需重建匹配的向量库，另开实验版本。

### 24　版权、隐私、安全和环境怎么考虑？

**How do you control external processing and environmental cost?**

Local lookup avoids transmitting the question. Vector retrieval sends the query to the embedding service. Generation uses only passages cleared for that use. The software package excludes credentials, the index and protected sources. Avoiding requests reduces remote activity, but the project measured no carbon or energy saving.

检索方式决定哪些信息出机。在线向量服务会收到问题，生成服务只应收到获准的候选段。软件包剔除密钥、受限库和原文。减少请求能减少远程处理，但没有实测能耗，不能报减碳百分比。

### 25　如果再做一次，你最先改什么？

**What would you change before another experiment?**

I would collect questions from readers who did not design the system. I would check whether the rubric asks for more than the question, mark alternative valid passages and obtain permitted competing editions. I would preserve rejected drafts only under a clear retention policy. These changes would make the conclusions easier to interpret.

先解决评估能不能真实反映用户需求。让未参与开发的人出题，先核题面与必答点、标多个可接受出处，再补获准双版。只有在明确保存权限和期限后才保留被拒草稿。

## 三轮模拟答辩

每轮先用英文给出 15 秒结论，再用中文限时 3–5 分钟回答下面五题。每次拿一个具体案例收尾。三轮均为练习题，实际练习时间、卡住的问题及改进由本人事后记录。

| 轮次 | 抽题 | 现场加问 | 合格表现 |
|---|---|---|---|
| A 工程操作 | 01、03、05、06、23 | 现场关闭生成，展示缺版和证据不足 | 两种停止原因说得清，能指出原件位置 |
| B 研究可信度 | 07、08、10、12、13 | 画出 240、56、160、296、400 的映射 | 分母正确，承认共同偏差，解释保留失败的原因 |
| C 结论边界 | 14、16、17、19、22 | 不看稿解释 050 和 G4 | 能把检索、生成、引文、人工判定四步分开 |

[完整分析](../checks/analysis.json) · [分类结果](../tables/pooled-and-category.csv) · [固定段落对照](../tables/evidence.csv) · [版本分层](../tables/editions.csv) · [原始失败清单](../tables/failed-first-attempts.csv)
