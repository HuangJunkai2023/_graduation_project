"""Resolve scope from user utterances only, never from generated facts."""
import re
from .documents import standards, STANDARD


FOLLOW_UP = re.compile(r"(?:上面|刚才|前面|前述|上文|之前)(?:的)?(?:这|那|提到的)?(?:一)?(?:个|版|份|条|标准|文件)|它|该标准|该规范|这份|这个|上述|其中|还有|继续|其.{0,6}(要求|规定)|^\s*那|^是否.{0,20}[？?呢]?$")
PLURAL_SCOPE = re.compile(r"两者|二者|两份(?:标准|规范|文件)|两项标准|两个标准|各自的规定|两版|两个版本")
CHOICE_ONLY = re.compile(r"\s*(?:我(?:指|说|选|想查|要查)(?:的)?(?:是)?|指的是|请(?:查询|查)|用|选|就|按|是)?\s*[。？！?吧的]*\s*")


def scope_labels(query):
    return [f"{family}-{year}" if year else family for family, year in standards(query)]


def pending_selection(question, requested, choices, pending):
    """Resolve a short reply to the preceding scope question using only user-specified labels."""
    if requested and CHOICE_ONLY.fullmatch(STANDARD.sub("", question)):
        if len(requested) == 1 and not requested[0][1]:
            matching = [option for option in choices if standards(option)[0][0] == requested[0][0]]
            if len(matching) > 1:
                return pending, "clarify_context"
            if matching:
                return f"{matching[0]} {pending}", None
        return f"{' '.join(scope_labels(question))} {pending}", None
    ordinal = re.fullmatch(r"\s*(?:我选|我指的是|是)?(前者|后者|第一份|第二份)呢?[。？！?\s]*", question)
    if ordinal and len(choices) != 2:
        return pending, "clarify_context"
    if ordinal:
        index = 0 if ordinal[1] in ("前者", "第一份") else 1
        return f"{choices[index]} {pending}", None
    if re.fullmatch(r"\s*(?:请)?(?:两者|二者|两份|两版)(?:都|分别)?(?:查|说明|比较|讲)?[。？！?！\s]*", question):
        return f"{' '.join(choices)} 分别查询：{pending}", None
    year = re.fullmatch(r"\s*(?:我指的是|我选|是)?((?:19|20)\d{2})(?:年版|年|版)?[。？！?！\s]*", question)
    if year:
        matching = [option for option in choices if option.endswith("-" + year[1])]
        if len(matching) == 1:
            return f"{matching[0]} {pending}", None
        return pending, "clarify_context"
    if re.fullmatch(r"\s*(?:就是|还是|我指的是)?(?:它|这个|那个|该标准|这份|那份)呢?[。？！?\s]*", question):
        return pending, "clarify_context"
    return None


def resolve_query(question, history, edition_filter=True):
    # Explicit standard overrides the previous topic. A bare edition can inherit it.
    requested = standards(question)
    last = history[-1] if history else {}
    previous = last.get("resolved_query", last.get("question", ""))
    choices = last.get("clarification_options", [])
    pending = last.get("pending_question", "")
    if pending and choices:
        selection = pending_selection(question, requested, choices, pending)
        if selection is not None:
            return selection
    # An edition written separately, e.g. TB/T 9000 的 2010 年版.
    if requested and edition_filter and len(requested) == 1 and not requested[0][1]:
        body = STANDARD.sub("", question)
        years = set(re.findall(r"(?<!\d)((?:19|20)\d{2})\s*年?\s*版", body))
        if len(years) > 1:
            return question, "clarify_edition"
        if years:
            return f"{requested[0][0]}-{years.pop()} {body}", None
    if requested:
        # A bare contradictory edition must not be silently discarded when an
        # explicit standard identifier already supplies another year.
        if edition_filter and len(requested) == 1 and requested[0][1]:
            remainder = STANDARD.sub('', question)
            bare_editions = re.findall(r'(?<!\d)((?:19|20)\d{2})\s*(?:年版|版)', remainder)
            if any(year != requested[0][1] for year in bare_editions):
                return question, 'clarify_edition'
        return question, None
    year = re.search(r"(?<!\d)((?:19|20)\d{2})\s*(?:年版|版|年(?!\d))", question)
    if not year:
        year = re.fullmatch(r"\s*((?:19|20)\d{2})[?？。\s]*", question)
    prior = standards(previous)
    if year and prior and len(prior)==1:
        topic = STANDARD.sub("", previous)
        topic = re.sub(r"(?<!\d)(?:19|20)\d{2}\s*年?版", "", topic).strip()
        if re.fullmatch(r"\s*(?:那|换成|改为|请查|看)?\s*(?:19|20)\d{2}(?:年版|版|年)?呢?[?？。\s]*", question):
            return f"{prior[0][0]}-{year[1]} {topic[-600:]}", None
        return f"{prior[0][0]}-{year[1]} {question}", None
    if PLURAL_SCOPE.search(question) and len(prior) > 1:
        return f"{previous[-600:]}\n追问：{question}", None
    if FOLLOW_UP.search(question):
        if len(prior) > 1 or choices:
            return question, "clarify_context"
        if not previous: return question, "clarify_context"
        # Use only the prior user's resolved question, never a model answer as evidence.
        return f"{previous[-600:]}\n追问：{question}", None
    return question, None


