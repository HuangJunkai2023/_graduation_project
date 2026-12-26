"""Fixed supplemental items. New page anchors, no copied standards or generated outcomes.
Each tuple identifies a single factual target. Multiple chunk prefixes denote overlapping spans.
"""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
APP = ROOT / "project/qa_system"
PRIVATE = APP / "runtime/iteration-20261226/supplement-v1"
DATA = APP / "runtime/research"
FREEZE = DATA / "freezes/closing-v1"
SOURCE = ROOT / "outputs/midterm-v2/research"
RUN = "supplement-20261226-v1"
STANDARDS = {
    "TBT2809": "TB/T 2809-2017", "TBT3329": "TB/T 3329-2013", "TB10421": "TB 10421-2018",
    "QCR9658": "Q/CR 9658-2017", "TBT2180": "TB/T 2180-2018",
}
# ID, document, location, visual clause or plain topic, chunk prefixes, two paired queries.
FACTS = [
 ("F01","TBT2809","段落173","overload duration",["b63cdb"],
  "接触线载流量试验中的过载载流量试验持续多久？","给接触线做过载通电测试，要保持多长时间？"),
 ("F02","TBT2809","段落183","joint prohibition",["16dd18"],
  "接触线是否允许存在焊接接头？","给电车供电的接触线能用焊接的办法接起来吗？"),
 ("F03","TBT2809","段落186","layer separator",["b25b8b"],
  "接触线卷绕在线盘上时，层间应使用何种衬垫？","把接触线一层层绕在盘上，两层之间该垫什么？"),
 ("F04","TBT3329","段落177","5.1.5",["aef0ac"],
  "槽道及 T 型螺栓表面禁止出现哪些缺陷？","隧道里固定用的槽道和配套的 T 形螺丝，外表有什么毛病就不能用？"),
 ("F05","TBT3329","段落180","5.2.2",["627fdf"],
  "预埋槽道与锚杆在材质选择上有什么一致性要求？","埋在隧道里的槽道和固定它的锚杆，能用两种不同的料吗？"),
 ("F06","TBT3329","段落205","5.3.1.4",["828f82"],
  "槽道扭转度的限值是多少，是否允许等于该值？","一米长的槽道最多能扭多少度，正好到限值算合格吗？"),
 ("F07","TB10421","PDF第89页","5.15.1(2)",["918cc3"],
  "腕臂预配时，连接螺栓紧固到位后用何种工具画标示线？","装腕臂时把螺栓拧紧后，用什么笔做记号？"),
 ("F08","TB10421","PDF第95页","5.20.4",["0111ae"],
  "曲线区段接触线吊弦线夹连接螺栓的穿向如何规定？","铁路线拐弯的地方，固定接触线吊弦夹子的螺栓应该从哪边穿到哪边？"),
 ("F09","TB10421","PDF第101页","5.23.4",["dc4d33"],
  "压接型电连接线夹的压接操作应以什么文件为依据？","做电连接时要把线夹压紧，具体怎么压该看哪份说明？"),
 ("F10","QCR9658","PDF第113页","6.6.4(2)",["d8262f"],
  "附加导线相对承力索和接触线宜按何种顺序架设？","附加的那根线，通常该在承力索和接触线之前还是之后装？"),
 ("F11","QCR9658","PDF第125页","6.11.3(3)",["25bb13","baa273"],
  "定位装置预配时，水平或抬头的定位管应加装什么端部配件？","定位管是平的或者管头朝上，管口要配个什么东西？"),
 ("F12","QCR9658","PDF第131页","6.13.8(1)",["d94f0f"],
  "电连接线夹与承力索、接触线等的接触面清洁后应涂什么？","把电连接夹跟线接触的地方擦干净后，接着要抹什么？"),
]
# Pair ID, risk, document, chunk prefix and two different questions about the same single passage.
PAIRS = [
 ("G1","device","TBT2180","4c7a1000",
  "导线拨线装置的拨线范围，左右各不应小于多少毫米？","抬拨线装置距线路中心的左右拨线值应大于多少毫米？"),
 ("G2","adjacent_clause","TBT3329","aa5ed3",
  "第5.3.1.2条对槽道制造长度的下限有何规定？","第5.3.1.3条对槽道总弯曲度的上限有何规定？"),
 ("G3","condition","TBT2809","2e0661",
  "在规定试验张力下完成振动和疲劳试验后，试样是否允许断裂？","仅完成高温热循环试验后，试样是否允许断裂？"),
 ("G4","quantity_and_unit","TBT2809","71f67a",
  "用浮力法测量接触线密度时，应制备多长的试样（mm）？","用浮力法测量接触线密度时，应制备多重的试样（g）？"),
]


def queries():
    for fid, doc, loc, clause, chunks, technical, plain in FACTS:
        for scoped in (True, False):
            for style, wording in (("technical", technical), ("plain", plain)):
                prefix = "依据" + STANDARDS[doc] + "，" if scoped else ""
                yield dict(id=f"{fid}-{'named' if scoped else 'open'}-{style}", fact=fid, doc=doc,
                           scoped=scoped, style=style, query=prefix+wording, location=loc,
                           clause=clause, targets=chunks)


def scenarios():
    for gid, kind, doc, chunk, sufficient, insufficient in PAIRS:
        for variant, wording in (("S", sufficient), ("I", insufficient)):
            yield dict(id=gid+variant, pair=gid, risk=kind, doc=doc, source=chunk,
                       query="依据"+STANDARDS[doc]+"，"+wording, sufficient=variant == "S")


def version_reserve():
    records = json.loads((SOURCE/"clause_plan.json").read_text(encoding="utf-8"))["records"]
    return [r for r in records if r["topic"] in ("A", "C", "E", "G")]
