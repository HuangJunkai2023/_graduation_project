# OCS demonstration · 本人录音用中英文稿

每段对应视频中的时间。录音只读英文，小标题和中文供对照。录音者先核实第一人称叙述，亲自操作并能解释相关步骤。当前字幕版未录入本人声音。

总时长 04:27，英文按空白分词共 576 词。建议约每分钟 129 词，数字和缩写按自然读法留停顿。

## 01　00:00–00:11　Overhead contact system standards

I am Junkai Huang. This is my question-answering system for railway overhead contact standards. It helps a reader find a requirement and inspect the source.

我是黄俊凯。这是我研究的接触网标准问答系统。它帮助读者找到要求并核对原文。

## 02　00:11–00:24　Two devices on the same page

These two devices share a number. Only the first limit includes exactly six hundred millimetres. A correct page number can still lead to the wrong engineering interpretation.

两种装置都写了 600 毫米，但只有第一条包含这个边界。即使找对了页码，仍然可能把工程含义解释错。

## 03　00:24–00:38　From a document to a cited claim

The system indexes permitted PDF and Word documents, retaining their editions and exact locations. It ranks passages, checks the evidence and verifies quotations in responses from DeepSeek.

系统为许可使用的 PDF 和 Word 文件建索引，同时保留版本和具体位置。系统给段落排序、筛选证据并校验 DeepSeek 回答中的引文。

## 04　00:38–00:49　1    Check the local collection

The local index contains twenty-five standards and 3,341 passages with matching vectors. Generation is off. This keyword search stays on the computer.

本地索引包含 25 份标准、3,341 个段落和对应的向量。目前关闭生成，关键词检索完全在本机进行。

## 05　00:49–01:00　2    Find the instrument specification

I select the torque instrument question. BM25 looks for matching terms within the requested edition. The result identifies the source file and page ten.

我选择扭矩测试仪问题。BM25 在指定版本中寻找匹配的词项。结果给出了来源文件和第 10 页。

## 06　01:00–01:12　3    Inspect the original symbol

I open the magnified passage. The reader can compare the original symbol with the extracted text. Instrument precision and assembly tolerance describe different things. Only a narrow excerpt is shown here.

我打开相关原文的放大视图，对照抽取文字和原件上的符号。仪器精度和装配公差含义不同。画面仅保留一小段原文。

## 07　01:12–01:23　4    Ask about two editions

Next, I mention two years without choosing one. The conversation retains the standard number. The interface asks me to choose which edition to search.

我在追问里给出两个年份，但没有指定哪一个。对话保留之前的标准号。界面让我先选择要查的版本。

## 08　01:23–01:34　5    Select an unavailable edition

I choose the older edition. The collection does not contain it, so the request stops. No replacement edition is used and no generation call is made.

我选择较早版本。库中没有收录该版，所以请求停止。系统没有改用其他版本，也没有发起生成请求。

## 09　01:34–01:45　6    Change the conversation

I clear the conversation and mention two different standards in a new query. This deliberately creates two possible references for my next question.

我清空对话，在新查询里提到两份不同的标准。这就为下一句追问设置了两个可能的指代对象。

## 10　01:45–01:56　7    Resolve an ambiguous reference

I ask for the minimum length in that standard. Which document does that mean? Both document identifiers are offered for clarification.

我问“那该标准的最小长度呢”。这里的“该标准”究竟是哪一份？系统提供两个编号，让我选定范围。

## 11　01:56–02:07　8    Check whether a passage survives

Selecting the first standard resolves the reference, but no passage clears the evidence threshold. This stop has a different cause from the missing edition.

选择第一份之后，指代明确了，却没有段落通过证据门槛。这次停止的原因与缺少版本不同。

## 12　02:07–02:20　9    Inspect an answer and its quotation

For reproducibility, I now replay a stored response. There is no new model call. The answer includes a source number. The quotation below links it to page six of the document.

为了便于复现，现在切换到存档回答，不再调用模型。回答带有来源编号，下方引文指向文件第 6 页。

## 13　02:20–02:32　10    See why a draft was withheld

For the instrument question, the saved response fails a quantity check. The warning directs the user back to the source. It does not prove the draft was false.

对仪器精度题，存档回答没有通过量值检查。警告把读者引回原文。它本身不能证明草稿一定错误。

## 14　02:32–02:51　11    Change only the requested quantity

Here both questions use the same passage. The first asks about length, the second about mass. Both passed the gate. The second draft gave a length when asked for mass. A revised display check now holds that draft. This example helped design the fix.

两题使用相同的段落。第一题问长度，第二题问质量。两题都通过门控。第二份草稿用长度回答了质量问题。修改后的展示检查会拦下这条草稿。这一案例也参与了规则设计。

## 15　02:51–03:03　12    Identify which component stopped

In this pair the second question needs an adjacent clause that the passage lacks. This time the model declined. The gate had already admitted the passage.

这一组中，第二题需要相邻条款，但固定的证据段没有包含。这次是模型拒答。门控早已放行了这段证据。

## 16　03:03–03:16　Validation on a frozen benchmark

Twenty development questions fixed the settings. Eighty test questions ran under five configurations. All four hundred first attempts count, including nine citation failures.

用 20 道开发题选参数，80 道测试题分别运行五种配置。400 次首次结果全部保留，包括 9 次引文失败。

## 17　03:16–03:30　Who assessed the answers?

Matching evidence and answers yielded 296 distinct grading records, covering 534 claims. The same assistant prepared and graded the questions. Masking configuration names cannot remove shared bias.

证据和回答一致时共用一次判定，共得到 296 条评分记录，涉及 534 条主张。同一助手生成问题并初评回答。隐藏配置名无法消除共同偏差。

## 18　03:30–03:42　How often was the target retrieved?

Hybrid found sixty-one targets, more than Dense and one fewer than BM25. Every answerable item already identified its standard and year, directly or through the conversation.

Hybrid 命中 61 道，多于 Dense，比 BM25 少一道。每道可答题都直接给出或从上文继承了标准和版本。

## 19　03:42–03:56　What changes when identifiers disappear?

I also compared twelve facts across four wording conditions. Look at the last row. For everyday wording without identifiers, Hybrid found nine targets and BM25 found two. The sample is small.

另选 12 个事实，每个事实设置四种问法。请看最后一行。无编号的口语问题中，Hybrid 命中 9 个，BM25 命中 2 个。样本仍小。

## 20　03:56–04:08　Did the gate prevent unsupported answers?

The gate saved four calls. Both configurations had one provisionally unsupported answer in eighty. The evidence supports a reduction in calls. A safety improvement remains unproven.

门控节省了四次调用，两组初评的无依据作答都是 1/80。数据支持调用减少，还不能证明安全性提高。

## 21　04:08–04:27　Use the original document to check the answer

Local lookup limits exposure. Remote processing requires permission for the source material. Skipping calls also reduces remote work. I did not measure energy savings. Use this tool for study and consultation only. Certification and operational decisions remain outside its scope.

本地检索减少外发。远程处理需要来源材料的授权。减少请求也能减少远程计算，项目没有实测节能量。工具仅供学习和查询，不用于认证或运营决策。
