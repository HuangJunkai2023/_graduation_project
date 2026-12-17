"""A single-file, private rehearsal desk. Derives slides, notes, timings and questions from the validated release."""
import base64
import json
from pathlib import Path
import re

from rounds import rounds, guide

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
TRAIN = PACK/'training'


def main():
    data = json.loads((HERE/'talk.json').read_text(encoding='utf8'))
    for row in data:
        image = (PACK/'previews'/f"slide-{row['page']:02}.png").read_bytes()
        row['img'] = 'data:image/png;base64,' + base64.b64encode(image).decode()

    time = json.loads((PACK/'validation/rehearsal.json').read_text(encoding='utf8'))['routes']
    questions = []
    text = (TRAIN/'OCS_Midterm_QA_CN_EN.md').read_text(encoding="utf8")
    for part in re.split(r'^### \d{2}　',text,flags=re.M)[1:]:
        q,cn,en,follow,answer = [s for s in part.strip().splitlines() if s.strip()][:5]
        questions.append([q,cn.split('**')[-1].strip(),en.split('**')[-1].strip(),
                          follow.split('**')[-1].strip(),answer])
    assert len(questions)==36
    assert len(guide)==15 and set(guide)=={i for _,qs in rounds for i in qs}
    for r in data:
        assert questions[r["qa"]-1][0].startswith(r["question"])
    sheet=['# 十五道必会题与三轮模拟', '', '每轮五题。先盖住答案，主答控制在 20 秒，再用 30 秒回应追问。第三轮限时五分钟。练习室里的自评只表示个人熟悉程度。','']
    for name,qs in rounds:
        sheet.extend(['## '+name,''])
        for idx in qs:
            q,cn,en,follow,deep=questions[idx-1]
            brief,check,src=guide[idx]
            sheet.extend([f"### {idx:02d}　"+q.split(' / ')[0],"","**20 秒回答**　"+brief,"","**展开**　"+cn,"","**追问**　"+follow.split(" / ")[0],"",deep.split(' / ')[0],"","**自查**　"+check,"","**依据**　"+src,""])
    (TRAIN/'十五道必会题与三轮模拟.md').write_text("\n".join(sheet),encoding='utf8')
    payload=json.dumps({"rows":data,"time":time,"qa":questions,"rounds":rounds,"guide":guide},ensure_ascii=False).replace("</","<\\/")
    page=(HERE/'practice.html').read_text(encoding='utf8').replace('/*PAYLOAD*/',payload)
    (TRAIN/'中期答辩练习室.html').write_text(page,encoding="utf8",newline="\n")


if __name__=="__main__":
    main()
