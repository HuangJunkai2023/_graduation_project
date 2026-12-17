"""Resolve scope from user utterances only, never from generated facts."""
import re
from .documents import standards, STANDARD


FOLLOW_UP = re.compile(r"(?:上面|刚才|前面|前述|上文|之前)(?:的)?(?:这|那|提到的)?(?:一)?(?:个|版|份|条|标准|文件)|它|该标准|该规范|这份|这个|上述|其中|还有|继续|其.{0,6}(要求|规定)|^\s*那|^是否.{0,20}[？?呢]?$")
PLURAL_SCOPE = re.compile(r"两者|二者|两份(?:标准|规范|文件)|两项标准|两个标准|各自的规定|两版|两个版本")
CHOICE_ONLY = re.compile(r"\s*(?:我(?:指|说|选|想查|要查)(?:的)?(?:是)?|指的是|请(?:查询|查)|用|选|就|按|是)?\s*[。？！?吧的]*\s*")
EDITION = re.compile(
    r"(?<!\d)((?:19|20)\d{2})\s*(?:年?\s*版|(?=(?:或|还是|和|与|、|及)\s*(?:19|20)\d{2}\s*年?\s*版))"
)
YEAR_REPLY = re.compile(r"\s*(?:那|换成|改为|请查|看|按)?\s*((?:19|20)\d{2})(?:年版|版|年)?呢?[?？。\s]*")
COMPARE = re.compile(r"比较|对比|差异|区别|不同之处|分别|各自|两版都")


def scope_labels(query):
    return [f"{family}-{year}" if year else family for family, year in standards(query)]


def separate_years(question):
    """Collect edition cues independently of their order, ignoring ordinary event dates."""
    reply = YEAR_REPLY.fullmatch(question)
    if reply:
        return [reply[1]]
    years = EDITION.findall(STANDARD.sub(" ", question))
    for match in STANDARD.finditer(question):
        # Two common spellings without a hyphen: 按2010年TB/T 2073 and TB/T 2073 2010.
        before = re.search(r"(?:按|依据|用|查)\s*((?:19|20)\d{2})\s*年\s*$", question[:match.start()])
        if before:
            years.append(before[1])
        if not match["year"]:
            after = re.match(r"\s+((?:19|20)\d{2})(?=\s|[，。？、?]|$)", question[match.end():])
            if after:
                years.append(after[1])
    return list(dict.fromkeys(years))


def edition_choices(family, years, question, previous):
    """Keep every explicitly mentioned year. Only a deliberate comparison may use both."""
    labels = " ".join(f"{family}-{year}" for year in years)
    if COMPARE.search(question):
        if standards(question) == [(family, year) for year in years]:
            return question, None
        topic = EDITION.sub("", STANDARD.sub("", previous)).strip()[-600:]
        return f"{labels} {topic} {STANDARD.sub('', question)}".strip(), None
    body = EDITION.sub("", STANDARD.sub("", question)).strip()
    if previous and re.fullmatch(r"(?:那|按|或|还是|和|与|、|及|呢|[?？。\s])*", body):
        body = EDITION.sub("", STANDARD.sub("", previous)).strip()[-600:]
    query = f"{labels} {body}".strip()
    return query, "clarify_edition"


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
            if not selection[1] and separate_years(pending):
                # A choice may supply a family, but must not erase a pending edition.
                return resolve_query(selection[0], [], edition_filter)
            return selection
    elif pending and requested and CHOICE_ONLY.fullmatch(STANDARD.sub("", question)):
        question = f"{question} {pending}"

    years = separate_years(question)
    if pending and not choices and not requested and not years and FOLLOW_UP.search(question):
        return pending, "clarify_context"
    if requested:
        if edition_filter and len({family for family, _ in requested}) == 1:
            family = requested[0][0]
            specified = [year for _, year in requested if year]
            combined = list(dict.fromkeys(specified + years))
            if len(combined) > 1:
                return edition_choices(family, combined, question, "")
            if years and not specified:
                return f"{family}-{years[0]} {STANDARD.sub('', question)}", None
        elif edition_filter and years:
            # A free-standing year is ambiguous across several standard families.
            return question, "clarify_edition"
        return question, None
    prior = standards(previous)
    if years and len({family for family, _ in prior}) == 1:
        family = prior[0][0]
        if edition_filter and len(years) > 1:
            return edition_choices(family, years, question, previous)
        topic = question
        if YEAR_REPLY.fullmatch(question):
            topic = EDITION.sub("", STANDARD.sub("", previous)).strip()[-600:]
        return f"{family}-{years[0]} {topic}", None
    if years and edition_filter:
        return question, "clarify_context"
    if PLURAL_SCOPE.search(question) and len(prior) > 1:
        return f"{previous[-600:]}\n追问：{question}", None
    if FOLLOW_UP.search(question):
        if len(prior) > 1 or choices:
            return question, "clarify_context"
        if not previous: return question, "clarify_context"
        # Use only the prior user's resolved question, never a model answer as evidence.
        return f"{previous[-600:]}\n追问：{question}", None
    return question, None


