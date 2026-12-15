"""Plot observed retention from the dated receipt. Requires Pillow and Segoe UI."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

folder = Path(__file__).resolve().parent
arms = json.loads((folder / "scope_2026-12-15.json").read_text(encoding="utf8"))["archive"]["arms"]
data = [arms[name]["test"]["unanswerable"] for name in ("B3", "A2")]
assert all(r["questions"] == 16 and r["candidates"] == 50 for r in data)
assert [r["actually_retained"] for r in data] == [28, 50]
assert all(arm["test"]["answerable"]["actually_retained"] ==
           arm["test"]["answerable"]["candidates"] == 320 for arm in arms.values())
img = Image.new("RGB", (1520, 718), "white")
draw = ImageDraw.Draw(img)
ink, grey, blue, teal, pale = "#15324c", "#405c70", "#245d94", "#006f65", "#e1e9ef"


def label(x, y, text, size, colour=ink, bold=False, anchor="lt", max_width=None):
    font = ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    box = draw.textbbox((x, y), text, font=font, anchor=anchor)
    assert 0 <= box[0] < box[2] <= img.width and 0 <= box[1] < box[3] <= img.height, text
    if max_width:
        assert box[2] - box[0] <= max_width, text
    draw.text((x, y), text, font=font, anchor=anchor, fill=colour)


label(60, 45, "EVIDENCE GATE     /     WEEK 15", 25, teal, True)
label(60, 105, "Which passages reached the next stage?", 58, ink, True)
label(60, 196, "16 unanswerable questions. Each run retrieved 50 candidate passages in total.", 34, grey)
x0, width = 350, 855
for i, r in enumerate(data):
    y = 290 + 123 * i
    kept = r["actually_retained"]
    label(60, y + 14, ("B3   Gate on", "A2   Gate off")[i], 37, ink, True, max_width=275)
    colour = (teal, blue)[i]
    end = x0 + round(width * kept / r["candidates"])
    draw.rectangle((x0, y, x0+width, y+70), fill=pale)
    draw.rectangle((x0, y, end, y+70), fill=colour)
    label(x0+24, y+18, f"{kept} retained", 31, "white", True)
    if end < x0+width:
        label(end+20, y+18, f"{r['candidates']-kept} removed", 31, ink, True)
    label(1450, y+10, f"{kept} / 50", 42, colour, True, "rt", 226)
draw.line((60, 535, 1460, 535), fill="#bdceda", width=2)
label(60, 572, "On the 64 answerable questions, both runs kept all 320 candidates.", 34, ink, True)
label(60, 647, "First attempts on 12 November 2026, checked on 15 December. Repeated passages count each time.", 27, grey)
img.save(folder / "retained_passages.png", optimize=True)
