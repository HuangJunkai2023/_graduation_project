"""Conservative checks on explicit engineering quantities, never a semantic grade."""
from dataclasses import dataclass
from decimal import Decimal
import re
import unicodedata

# Units are case sensitive. No inferred conversions, OCR repair or table-header propagation.
_UNIT = (r"(?:N[·⋅.]?m|kN|MPa|kPa|Pa|W/m2|kW|W|mm/min|mm/s|mm[23]|cm[23]|m[23]|mm|cm|"
         r"km/h|m/s2|m/s|km|kg|g|kV|mV|kA|mA|μA|kHz|Hz|min|ms|°C|%|‰|°|N|V|A|m|s|h)"
         r"(?![a-zA-Z0-9/])")
_NUM = r"[±+\-]?\s*(?:\d{1,3}(?: \d{3})+(?!\d)|\d+)(?:\.\d+)?"
_PATTERN = re.compile(
    rf"(?<![\d.])(?P<lo>{_NUM})\s*(?:(?P<unit1>{_UNIT})?\s*"
    rf"(?P<sep>~|～|至|到|—|–|-)\s*(?P<hi>{_NUM})\s*)?(?P<unit>{_UNIT})"
)
_UNCERTAIN = re.compile(r"(?:[士土]\s*[+\-]?\s*[\dlI]|[大小优高低等]千|[≤≥<>]\s*[?？]|\ufffd\s*\d)")
_UNPARSED = re.compile(r"(?<![A-Za-z0-9.])[-+±]?\d+(?:\.\d+)?\s*(?:[A-Za-zμΩ℃°‰%]+(?:[/·][A-Za-z0-9]+)*)(?![A-Za-z])")
# Check inclusive forms before their strict suffixes.
_PREFIX = [
    ("ge", r"(?:≥|>=|大于(?:或)?等于|不(?:应|宜|得|可|能)?(?:小于|低于|少于)|至少|最小(?:值)?(?:为|是)?)"),
    ("le", r"(?:≤|<=|小于(?:或)?等于|不(?:应|宜|得|可|能)?(?:大于|高于|超过|多于)|至多|最多|最大(?:值)?(?:为|是)?)"),
    ("ne", r"(?:≠|!=|不等于)"),
    ("gt", r"(?:>|大于|超过|高于|多于)"),
    ("lt", r"(?:<|小于|低于|少于)"),
    ("better", r"优于"),
    ("worse", r"劣于"),
    ("around", r"(?:大约|约为|约|≈)"),
]
_PREFIX = [(tag, re.compile(pattern + r"(?:左右各|两侧各|每侧|各)?$")) for tag, pattern in _PREFIX]


@dataclass(frozen=True)
class Measure:
    relation: str
    first: tuple[str, Decimal]
    last: tuple[str, Decimal] | None
    unit: str


@dataclass(frozen=True)
class Finding:
    code: str
    message: str


def spacing(text):
    text = unicodedata.normalize("NFKC", text).replace("−", "-").replace("∼", "~")
    text = re.sub(r"(?<=\d)\.\s+(?=\d)", ".", text)
    text = re.sub(r"(?<=\d)\s*m\s+in(?![a-zA-Z])", " min", text)
    text = re.sub(r"\b(mm|km|m)\s*/\s*(min|s|h)(?![a-zA-Z])", r"\1/\2", text)
    text = re.sub(r"(?<=\d)(mm|km|m)\s*/\s*(min|s|h)(?![a-zA-Z])", r"\1/\2", text)
    return re.sub(r"N(?:\s*[·⋅.]\s*|\s+)m(?![a-zA-Z])", "N·m", text)


def _number(s):
    s = "".join(s.split())
    sign = s[:1] if s[:1] in {"+", "-", "±"} else ""
    return sign, Decimal(s[len(sign):])


def _relation(text, start, end):
    prefix = "".join(text[max(0, start-19):start].split())
    for tag, pattern in _PREFIX:
        if pattern.search(prefix):
            return tag
    suffix = text[end:].lstrip()
    if suffix.startswith(("以下", "以内", "以內")):
        return "le"
    if suffix.startswith("以上"):
        return "ge"
    if suffix.startswith("左右"):
        return "around"
    return "value"


def cropped_bound(before, quote):
    """A quote starting inside '不小于600 mm' can invert or drop the bound."""
    if not re.match(r"\s*(?:[±+\-−]?\s*\d|左右各|[大小高低]于|超过)", quote):
        return False
    return bool(re.search(r"(?:不(?:应|宜|得|可|能)?|[±+\-−≤≥<>]|[大小高低]于|超过|至少|至多)$",
                          "".join(before[-14:].split())))


def scan(text):
    """One token per range. Its lower endpoint cannot be borrowed from elsewhere."""
    text = spacing(text)
    spans, measures = [], []
    for match in _PATTERN.finditer(text):
        if match["unit1"] and match["unit1"] != match["unit"]:
            return set(), True
        spans.append(match.span())
        measures.append(Measure(_relation(text, *match.span()), _number(match["lo"]),
                                _number(match["hi"]) if match["hi"] else None, match["unit"]))
    unknown = any(not any(a <= m.start() < b for a, b in spans) for m in _UNPARSED.finditer(text))
    return set(measures), unknown


def check_measures(statement, quotes):
    requested, unknown = scan(statement)
    if unknown:
        return Finding("unparsed_measure", "出现暂不能可靠解析的量值或单位，请查看原件。")
    if not requested:
        if re.search(r"(?:长度|高度|速度|力矩|精度|范围|电流|温度)(?:应)?(?:为|是|为约)\s*[±+\-]?\d+(?:\.\d+)?(?=[。，,；;]|$)", statement):
            return Finding("missing_unit", "回答中可能遗漏量值单位，请查看原件。")
        return None
    evidence = set()
    for quote in quotes:
        if _UNCERTAIN.search(quote):
            return Finding("uncertain_symbol", "引文的符号或比较词疑似识别有误，请在原页核对。")
        measures, _ = scan(quote)
        evidence.update(measures)
    missing = requested - evidence
    if not missing:
        return None
    if any((a.first, a.last, a.unit) == (b.first, b.last, b.unit)
           for a in missing for b in evidence):
        return Finding("relation_mismatch", "上下限或边界是否包含等号与引文不一致，请核对原件。")
    if any(a.last is not None for a in missing) or any(b.last is not None for b in evidence):
        return Finding("range_mismatch", "完整区间、两端数值或单位无法在同一处引文中核对。")
    return Finding("measure_mismatch", "量值、正负号或单位无法逐项核对，请查看原件及表头。")


# Only documented confusable terms. A neighbouring heading is a warning signal,
# never proof that a cropped line belongs to a particular clause.
_DEVICE = re.compile(r"导线拨线装置|抬拨线装置")


def device_warning(question, statement, quote, before, after):
    asked = set(_DEVICE.findall("".join(question.split())))
    stated = set(_DEVICE.findall("".join(statement.split())))
    if len(asked) != 1 or "拨线" not in quote + statement:
        return None
    target = next(iter(asked))
    names = _DEVICE.findall("".join(quote.split()))
    previous = _DEVICE.findall("".join(before[-90:].split()))
    following = _DEVICE.findall("".join(after[:55].split()))
    nearby = names or previous[-1:] or following[:1]
    if stated - asked or set(nearby) - asked:
        return Finding("device_context", f"提问指定{target}，引文或相邻文字出现另一装置，需核对条款归属。")
    return None
