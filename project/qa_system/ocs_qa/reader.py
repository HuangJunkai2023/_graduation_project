"""Reading aids for extracted passages. Preserve the original quotes and page images."""
from hashlib import sha256
from pathlib import Path
from difflib import SequenceMatcher
from .documents import STANDARD
import re

import pymupdf

from .grounding import validate_response
from .preprocessing import content_terms


def _spacing(text):
    # Normalise only line/word spacing in an explicit unit or a split decimal.
    text = re.sub(r"(\d)\.\s+(?=\d)", r"\1.", text)
    text = re.sub(r"(?<=\d)\s*m\s+in(?![a-zA-Z])", " min", text)
    return re.sub(r"(?<=\d)\s*km\s*/\s*h(?![a-zA-Z])", " km/h", text)


def check_for_display(data, sources):
    """Run the locked validation with equivalent spacing, then return verbatim citations."""
    base = validate_response(data, sources)
    if base["status"] not in ("answered", "partial", "invalid_quantity"):
        return base
    if not all(isinstance(c, dict) for c in data["claims"]):
        return base
    clean = [{**c, "citations": [{**q, "quote": _spacing(q["quote"])} for q in c["citations"]]}
             for c in data["claims"] if isinstance(c, dict) and isinstance(c.get("citations"), list)
             and all(isinstance(q, dict) and isinstance(q.get("quote"), str) for q in c["citations"])]
    if len(clean) != len(data["claims"]):
        return base
    checked = validate_response({**data, "claims": clean}, sources)
    if checked["status"] in ("answered", "partial"):
        for item, raw in zip(checked["claims"], data["claims"]):
            for citation, original in zip(item["citations"], raw["citations"]):
                citation["quote"] = original["quote"]
        if base["status"] == "invalid_quantity":
            checked["review_warnings"].append("原文小数或单位存在断空格，已按连续字符比对。请核对原页。")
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

