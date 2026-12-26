"""The same bilingual cues drive the subtitles and per-section narration guide."""
from pathlib import Path
from textwrap import wrap

HERE=Path(__file__).resolve().parent
SCENES=[]


def scene(source,header,tag,*lines):
    SCENES.append(dict(source=source,header=header,tag=tag,lines=lines,duration=sum(x[0] for x in lines)))


scene("title","Overhead contact system standards","Project demonstration",
      (6,"I am Junkai Huang. This is my question-answering system for railway overhead contact standards.","我是黄俊凯。这是我研究的接触网标准问答系统。"),
      (5,"It helps a reader find a requirement and inspect the source.","它帮助读者找到要求并核对原文。"))
scene(4,"Two devices on the same page","Recorded case 050",
      (7,"These two devices share a number. Only the first limit includes exactly six hundred millimetres.","两种装置都写了 600 毫米，但只有第一条包含这个边界。"),
      (6,"A correct page number can still lead to the wrong engineering interpretation.","即使找对了页码，仍然可能把工程含义解释错。"))
scene(7,"From a document to a cited claim","System design",
      (7,"The system indexes permitted PDF and Word documents, retaining their editions and exact locations.","系统为许可使用的 PDF 和 Word 文件建索引，同时保留版本和具体位置。"),
      (7,"It ranks passages, checks the evidence and verifies quotations in responses from DeepSeek.","系统给段落排序、筛选证据并校验 DeepSeek 回答中的引文。"))
scene("home","1    Check the local collection","Live local session",
      (6,"The local index contains twenty-five standards and 3,341 passages with matching vectors.","本地索引包含 25 份标准、3,341 个段落和对应的向量。"),
      (5,"Generation is off. This keyword search stays on the computer.","目前关闭生成，关键词检索完全在本机进行。"))
scene("local","2    Find the instrument specification","Live BM25 search",
      (6,"I select the torque instrument question. BM25 looks for matching terms within the requested edition.","我选择扭矩测试仪问题。BM25 在指定版本中寻找匹配的词项。"),
      (5,"The result identifies the source file and page ten.","结果给出了来源文件和第 10 页。"))
scene("page","3    Inspect the original symbol","Limited PDF excerpt",
      (6,"I open the magnified passage. The reader can compare the original symbol with the extracted text.","我打开相关原文的放大视图，对照抽取文字和原件上的符号。"),
      (6,"Instrument precision and assembly tolerance describe different things. Only a narrow excerpt is shown here.","仪器精度和装配公差含义不同。画面仅保留一小段原文。"))
scene("year","4    Ask about two editions","Live follow-up",
      (6,"Next, I mention two years without choosing one. The conversation retains the standard number.","我在追问里给出两个年份，但没有指定哪一个。对话保留之前的标准号。"),
      (5,"The interface asks me to choose which edition to search.","界面让我先选择要查的版本。"))
scene("absent","5    Select an unavailable edition","Live edition check",
      (6,"I choose the older edition. The collection does not contain it, so the request stops.","我选择较早版本。库中没有收录该版，所以请求停止。"),
      (5,"No replacement edition is used and no generation call is made.","系统没有改用其他版本，也没有发起生成请求。"))
scene("compare","6    Change the conversation","Live local session",
      (6,"I clear the conversation and mention two different standards in a new query.","我清空对话，在新查询里提到两份不同的标准。"),
      (5,"This deliberately creates two possible references for my next question.","这就为下一句追问设置了两个可能的指代对象。"))
scene("context","7    Resolve an ambiguous reference","Live follow-up",
      (6,"I ask for the minimum length in that standard. Which document does that mean?","我问“那该标准的最小长度呢”。这里的“该标准”究竟是哪一份？"),
      (5,"Both document identifiers are offered for clarification.","系统提供两个编号，让我选定范围。"))
scene("stop","8    Check whether a passage survives","Live Evidence Gate",
      (6,"Selecting the first standard resolves the reference, but no passage clears the evidence threshold.","选择第一份之后，指代明确了，却没有段落通过证据门槛。"),
      (5,"This stop has a different cause from the missing edition.","这次停止的原因与缺少版本不同。"))
scene("cited","9    Inspect an answer and its quotation","Archived Pro response",
      (6,"For reproducibility, I now replay a stored response. There is no new model call.","为了便于复现，现在切换到存档回答，不再调用模型。"),
      (7,"The answer includes a source number. The quotation below links it to page six of the document.","回答带有来源编号，下方引文指向文件第 6 页。"))
scene("held","10    See why a draft was withheld","Archived Pro response",
      (6,"For the instrument question, the saved response fails a quantity check.","对仪器精度题，存档回答没有通过量值检查。"),
      (6,"The warning directs the user back to the source. It does not prove the draft was false.","警告把读者引回原文。它本身不能证明草稿一定错误。"))
scene("mass","11    Change only the requested quantity","Fixed passage replay",
      (7,"Here both questions use the same passage. The first asks about length, the second about mass.","两题使用相同的段落。第一题问长度，第二题问质量。"),
      (6,"Both passed the gate. The second draft gave a length when asked for mass.","两题都通过门控。第二份草稿用长度回答了质量问题。"),
      (6,"A revised display check now holds that draft. This example helped design the fix.","修改后的展示检查会拦下这条草稿。这一案例也参与了规则设计。"))
scene("refusal","12    Identify which component stopped","Fixed passage replay",
      (6,"In this pair the second question needs an adjacent clause that the passage lacks.","这一组中，第二题需要相邻条款，但固定的证据段没有包含。"),
      (6,"This time the model declined. The gate had already admitted the passage.","这次是模型拒答。门控早已放行了这段证据。"))
scene(8,"Validation on a frozen benchmark","First attempts",
      (7,"Twenty development questions fixed the settings. Eighty test questions ran under five configurations.","用 20 道开发题选参数，80 道测试题分别运行五种配置。"),
      (6,"All four hundred first attempts count, including nine citation failures.","400 次首次结果全部保留，包括 9 次引文失败。"))
scene(9,"Who assessed the answers?","Provisional grading",
      (7,"Matching evidence and answers yielded 296 distinct grading records, covering 534 claims.","证据和回答一致时共用一次判定，共得到 296 条评分记录，涉及 534 条主张。"),
      (7,"The same assistant prepared and graded the questions. Masking configuration names cannot remove shared bias.","同一助手生成问题并初评回答。隐藏配置名无法消除共同偏差。"))
scene(11,"How often was the target retrieved?","64 answerable items",
      (6,"Hybrid found sixty-one targets, more than Dense and one fewer than BM25.","Hybrid 命中 61 道，多于 Dense，比 BM25 少一道。"),
      (6,"Every answerable item already identified its standard and year, directly or through the conversation.","每道可答题都直接给出或从上文继承了标准和版本。"))
scene(12,"What changes when identifiers disappear?","Separate diagnostic",
      (7,"I also compared twelve facts across four wording conditions. Look at the last row.","另选 12 个事实，每个事实设置四种问法。请看最后一行。"),
      (7,"For everyday wording without identifiers, Hybrid found nine targets and BM25 found two. The sample is small.","无编号的口语问题中，Hybrid 命中 9 个，BM25 命中 2 个。样本仍小。"))
scene(14,"Did the gate prevent unsupported answers?","Main test",
      (6,"The gate saved four calls. Both configurations had one provisionally unsupported answer in eighty.","门控节省了四次调用，两组初评的无依据作答都是 1/80。"),
      (6,"The evidence supports a reduction in calls. A safety improvement remains unproven.","数据支持调用减少，还不能证明安全性提高。"))
scene(18,"Use the original document to check the answer","Scope and risk",
      (6,"Local lookup limits exposure. Remote processing requires permission for the source material.","本地检索减少外发。远程处理需要来源材料的授权。"),
      (6,"Skipping calls also reduces remote work. I did not measure energy savings.","减少请求也能减少远程计算，项目没有实测节能量。"),
      (7,"Use this tool for study and consultation only. Certification and operational decisions remain outside its scope.","工具仅供学习和查询，不用于认证或运营决策。"))


def stamp(s):
    return f"{s//3600:02d}:{s//60%60:02d}:{s%60:02d},000"


def balanced(sentence,lang):
    if lang=="CN":
        if len(sentence)<=28:
            return [sentence]
        splits=range(max(3,len(sentence)-30),min(31,len(sentence)-2))
        i=min(splits,key=lambda k:abs(k-len(sentence)/2)+(0 if sentence[k-1] in "。！？，、" else 4))
        return [sentence[:i].rstrip(),sentence[i:].lstrip()]
    if len(sentence)<=57:
        return [sentence]
    indices=[i for i,c in enumerate(sentence) if c==" " and i<65 and len(sentence)-i<66]
    k=min(indices,key=lambda i:abs(i-len(sentence)/2)+(0 if sentence[i-1] in ".,?!" else 6))
    return [sentence[:k],sentence[k+1:]]


def write():
    subs={"EN":[],"CN":[]}
    md=["# OCS demonstration · 本人录音用中英文稿","","每段对应视频中的时间。录音只读英文，小标题和中文供对照。录音者先核实第一人称叙述，亲自操作并能解释相关步骤。当前字幕版未录入本人声音。"]
    time=0
    count=0
    words=0
    for j,sc in enumerate(SCENES,1):
        sc["start"]=time
        end=time+sc["duration"]
        md += ["",f"## {j:02d}　{stamp(time)[3:8]}–{stamp(end)[3:8]}　{sc['header']}",""]
        md.append(" ".join(x[1] for x in sc["lines"]))
        md.extend(["","".join(x[2] for x in sc["lines"])])
        for seconds,en,cn in sc["lines"]:
            words+=len(en.split())
            count+=1
            for key,txt in [("EN",en),("CN",cn)]:
                lines="\n".join(balanced(txt,key))
                subs[key].append(f"{count}\n{stamp(time)} --> {stamp(time+seconds)}\n{lines}\n")
            time+=seconds
    for lang,cues in subs.items():
        (HERE/f"OCS_Demo_{lang}.srt").write_text("\n".join(cues),encoding="utf8",newline="\n")
    md.insert(3,f"\n总时长 {stamp(time)[3:8]}，英文按空白分词共 {words} 词。建议约每分钟 {round(words*60/time)} 词，数字和缩写按自然读法留停顿。")
    (HERE/"OCS_Demo_CN_EN_Script.md").write_text("\n".join(md)+"\n",encoding="utf8",newline="\n")
    print("Video seconds, cues, words",time,count,words)
    assert time<=300
    return time


if __name__=="__main__":
    write()
