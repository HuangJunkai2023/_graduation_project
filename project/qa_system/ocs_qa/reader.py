"""Reading aids for extracted passages. Preserve the original quotes and page images."""
from hashlib import sha256
from pathlib import Path
from difflib import SequenceMatcher
from .documents import STANDARD
import re

import pymupdf

from .grounding import validate_response
from .preprocessing import content_terms


def check_for_display(data, sources, question=""):
    return validate_response(data, sources, question)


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

