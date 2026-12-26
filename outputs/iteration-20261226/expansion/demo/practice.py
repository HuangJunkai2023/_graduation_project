"""Generate an offline bilingual teleprompter. Microphone access requires deliberate user action."""
import json
from cues import HERE, SCENES,stamp


def main():
    items=[]
    t=0
    for n,scene in enumerate(SCENES,1):
        start=t
        cues=[]
        for duration,en,cn in scene["lines"]:
            cues.append(dict(start=t,end=t+duration,en=en,cn=cn))
            t+=duration
        items.append(dict(title=scene["header"],time=stamp(start)[3:8],start=start,end=t,cues=cues))
    content=(HERE/"prompter.html.in").read_text(encoding="utf8")
    result=content.replace("__SECTIONS__",json.dumps(items,ensure_ascii=False)).replace("__TOTAL__",str(t))
    (HERE/"录音与跟读.html").write_text(result,encoding="utf8",newline="\n")


if __name__=="__main__":
    main()
