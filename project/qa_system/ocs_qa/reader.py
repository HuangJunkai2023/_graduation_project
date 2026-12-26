"""Reading aids for extracted passages. Preserve the original quotes and page images."""
from hashlib import sha256
from pathlib import Path
from difflib import SequenceMatcher
from .documents import STANDARD
import re

import pymupdf

from .grounding import _span, validate_response
from .quantities import scan
from .preprocessing import content_terms


_VALUE = r"(?:的)?(?:值|范围|限值|上限|下限|要求|最大值|最小值)?(?:应当|应|要|需|不得|不应)?(?:为|是|达到|超过|大于|小于|低于|高于)?多少"
_ASKED = {
    "质量": (rf"多重(?!复)|(?:质量|重量)(?:{_VALUE}|.{{0,8}}[（(](?:g|kg)[）)])", {"kg","g"}),
    "长度": (rf"多长(?!时间)|(?:长度|高度|宽度|直径|厚度)(?:{_VALUE}|几(?:毫|厘)?米|.{{0,8}}[（(](?:mm|m|cm)[）)])", {"m","mm","cm","km"}),
    "时间": (r"多久|多长时间|多少(?:分钟|秒|小时)", {"min","s","h","ms"}),
    "速度": (rf"(?<!加)速度(?:{_VALUE}|多快|.{{0,8}}[（(](?:m/s|km/h)[）)])", {"m/s","km/h","mm/s","mm/min"}),
    "电压": (rf"电压(?:{_VALUE}|.{{0,8}}[（(]k?V[）)])", {"V","kV","mV"}),
    "电流": (rf"电流(?:{_VALUE}|.{{0,8}}[（(][mk]?A[）)])", {"A","kA","mA","μA"}),
    "力矩": (rf"(?:扭矩|力矩){_VALUE}", {"N·m","Nm","N.m"}),
    "频率": (rf"频率{_VALUE}", {"Hz","kHz"}),
    "温度": (rf"温度{_VALUE}", {"°C"}),
    "加速度": (rf"加速度{_VALUE}", {"m/s2"}),
}


_PROHIBITION = r"不允许|不准|禁止|严禁|不得|不应|不可"
_RULE = re.compile(rf"(?P<negative>{_PROHIBITION}|(?P<positive>允许|可以|可|应当|必须|应))"
                   r"(?P<phrase>(?:出现|存在|产生|发生|安装|使用|采用|设置|连接|有)[\u4e00-\u9fff]{2,20})")


def _direct_reversal(claim, context):
    """Catch explicit opposite instructions about the same verb and object only."""
    statement="".join(claim.split())
    raw="".join(context["quote"].split())
    previous="".join(context["before"].split())
    if previous.endswith("不") and re.match(r"允许|应|可|得|准",raw):
        raw="不"+raw
    for said in _RULE.finditer(statement):
        for cited in _RULE.finditer(raw):
            first,second=said["phrase"],cited["phrase"]
            if (first.startswith(second) or second.startswith(first)) and bool(said["positive"]) != bool(cited["positive"]):
                return True
    return False


def check_for_display(data, sources, question=""):
    """Post-study guard for a complete answer that addresses a different quantity."""
    checked = validate_response(data, sources, question)
    if checked["status"] not in ("answered","partial"):
        return checked
    by_number={s["source"]:s for s in sources}
    for claim in checked["claims"]:
        for cite in claim["citations"]:
            context=_span(by_number[cite["source"]],cite["quote"])
            if _direct_reversal(claim["text"],context):
                return {"status":"invalid_citation","error_code":"requirement_reversal",
                        "answer":"引文与回答对同一事项的允许或禁止要求可能相反，请核对原文和条件。",
                        "claims":[],"review_context":[context]}
    if checked["status"] == "partial":
        return checked
    missing = data.get("missing", "").strip(" 。，.\n\t")
    requested = [(name, units) for name, (pat, units) in _ASKED.items() if re.search(pat, question)]
    units = {measure.unit for c in checked["claims"] for measure in scan(c["text"])[0]}
    if len(requested) == 1 and units and not (units & requested[0][1]):
        cite = checked["claims"][0]["citations"][0]
        source = next(s for s in sources if s["source"] == cite["source"])
        return {"status": "invalid_quantity", "error_code": "requested_dimension",
                "answer": f"问题询问{requested[0][0]}，已核对的量值属于其他物理量。请检查原文是否提供所需信息。",
                "claims": [], "review_context": [_span(source, cite["quote"])]}
    if missing.lower() not in {"", "无", "无缺失", "没有", "none", "null", "n/a"}:
        return {"status": "invalid_response", "error_code": "conflicting_completeness",
                "answer": "模型同时标记了完整作答和缺失信息，暂缓展示。请核对原文或缩小问题范围。",
                "claims": []}
    return checked


def preview(source, query, *, quoted="", full=False):
    """Render a page or a magnified matching band from the very bytes whose hash was checked."""
    raw = Path(source["document"]["path"]).read_bytes()
    if sha256(raw).hexdigest() != source["document"]["id"]:
        raise ValueError("原件与入库文件指纹不同，请重新核对来源。")
    with pymupdf.open(stream=raw, filetype="pdf") as pdf:
        number = source["page"]
        if not isinstance(number, int) or not 1 <= number <= len(pdf):
            raise ValueError("无可用的文件页码。")
        page = pdf[number - 1]
        # Prefer a verbatim anchor. The fallback only labels a keyword match.
        terms = [w for w in content_terms(query) if len(w) >= 2 and w in source["text"]]
        anchors = [s[:18] for s in re.split(r"[\s，。；,、]+", quoted) if len(s) >= 6]
        topic = STANDARD.sub("", query)
        start, _, length = SequenceMatcher(None, topic, source["text"], autojunk=False).find_longest_match()
        if length >= 3:
            terms.append(topic[start:start+min(length, 18)])
        words = sorted(anchors, key=lambda x: -len(x)) + sorted(terms, key=lambda x: (-len(x), x))
        clip, term = page.rect, ""
        if not full and not page.rotation:
            for word in words[:20]:
                matches = page.search_for(word)
                if matches:
                    hit = matches[0]
                    clip = page.rect & pymupdf.Rect(0, hit.y0 - 54, page.rect.x1, hit.y1 + 54)
                    term = word
                    break
        zoom = min(4, 1600/max(clip.width, clip.height, 1))
        image = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False)
        return image.tobytes("png"), term

