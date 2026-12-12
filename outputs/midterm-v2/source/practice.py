"""A single-file, private rehearsal desk. Derives slides, notes, timings and questions from the validated release."""
import base64
import json
from pathlib import Path
import re

from build_training import CUES

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
TRAIN = PACK/'training'


def main():
    data = json.loads((HERE/'talk.json').read_text(encoding='utf8'))
    for row in data:
        image = (PACK/'previews'/f"slide-{row['page']:02}.png").read_bytes()
        row['img'] = 'data:image/png;base64,' + base64.b64encode(image).decode()
        row['cue'] = CUES.get(row['page'],'')
    time = json.loads((PACK/'validation/rehearsal.json').read_text(encoding='utf8'))['routes']
    questions = []
    text = (TRAIN/'OCS_Midterm_QA_CN_EN.md').read_text(encoding="utf8")
    for part in re.split(r'^### \d{2}　',text,flags=re.M)[1:]:
        q,cn,en,follow,answer = [s for s in part.strip().splitlines() if s.strip()][:5]
        questions.append([q,cn.split('**')[-1].strip(),en.split('**')[-1].strip(),
                          follow.split('**')[-1].strip(),answer])
    assert len(questions)==24
    payload=json.dumps({"rows":data,"time":time,"qa":questions},ensure_ascii=False).replace("</","<\\/")
    page=(HERE/'practice.html').read_text(encoding='utf8').replace('/*PAYLOAD*/',payload)
    (TRAIN/'中期答辩练习室.html').write_text(page,encoding="utf8",newline="\n")


if __name__=="__main__":
    main()
