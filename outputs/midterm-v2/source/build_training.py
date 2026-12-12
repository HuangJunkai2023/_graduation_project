"""Measure rendered narration, insert timed pointing cues and publish both page-matched scripts."""
import json
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
AUDIO = HERE.parents[2] / "project/qa_system/runtime/midterm-20261212/rehearsal"
CUES = {
    4: "指向接触线，再看右侧提问。",5:"先指扭矩的单位，再指向右侧百分数。",
    7: "上排沿实线读证据流，下排看三条出口。",8:"指上方回答，再指下方暂停提示与页码。",
    10: "先说分组，再点明每组的变量。",11:"先比证据列，再看整题正确列。",
    12: "指向左下角，说明 16 次只评首位条款，再看右侧的门控。",14:"先读深蓝和绿色，再看没命中的灰色。",
    15:"指向澄清按钮和下方待验证项。"
}
PAUSES = {
    ("en","full"): {5:2,8:2,11:2,12:2,14:1},
    ("zh","full"): {4:4,5:5,7:5,8:5,10:3,11:4,12:6,14:4,15:3},
    ("en","short"): {4:2,5:4,8:4,10:3,11:3,12:4,14:3,15:2},
    ("zh","short"): {4:4,5:6,8:6,10:3,11:4,12:6,14:5,15:4},
}
# The related-work slide comes immediately after the opening case.
CUES = {(n+1 if n>5 else n):cue for n,cue in CUES.items()}
CUES[6] = "从左向右对应研究依据和要检验的三个问题。"
CUES[12] = "先看顶端的命中和正确，再指向下面的成对差值。"
CUES[16] = "先指澄清选项，再沿时间顺序讲已完成和待验证的任务。"
PAUSES = {k:{(n+1 if n>5 else n):v for n,v in pauses.items()} for k,pauses in PAUSES.items()}
for language in ("en","zh"):
    PAUSES[language,"full"][6]=4
    for n in (8,12,13,16):
        p=PAUSES[language,"full"]
        p[n]=p.get(n,0)+2

def stamp(s):
    m, sec = divmod(round(s), 60)
    return f"{m}:{sec:02d}"

def render_route(rows, lang, route):
    parts = []
    speech_sum = 0
    pause_sum = 0
    out = AUDIO / f"route-{lang}-{route}.wav"
    with wave.open(str(out), "wb") as combined:
        for row in rows:
            n = row["page"]
            if n > 17 or (route == "short" and not row.get("short_"+lang)):
                continue
            with wave.open(str(AUDIO / f"{lang}-{route}-{n:02}.wav"), "rb") as f:
                if not parts:
                    combined.setparams(f.getparams())
                assert (combined.getframerate(), combined.getnchannels(), combined.getsampwidth()) == (f.getframerate(),f.getnchannels(),f.getsampwidth())
                speech = f.getnframes()/f.getframerate()
                pause = PAUSES[(lang, route)].get(n,0)
                combined.writeframes(f.readframes(f.getnframes()))
                pad = b"\x80" if f.getsampwidth() == 1 else b"\x00"*f.getsampwidth()
                combined.writeframes(pad*(round(pause*f.getframerate())*f.getnchannels()))
                start = speech_sum + pause_sum
                speech_sum += speech
                pause_sum += pause
                parts.append({"page":n, "start":round(start,2),"end":round(speech_sum+pause_sum,2),
                              "speech_seconds":round(speech,2),"pointing_seconds":pause})
    with wave.open(str(out), "rb") as f:
        duration = f.getnframes()/f.getframerate()
    assert abs(duration-speech_sum-pause_sum)<0.01
    return {"seconds":round(duration,2),"voice_seconds":round(speech_sum,2),"pointing_seconds":pause_sum,"pages":parts}

def write_script(rows, timing, route, path):
    short = route == "short"
    en,zh = (timing["routes"][f"{lang}_{route}"] for lang in ("en","zh"))
    title = "五分钟版" if short else "正式版"
    text = [f"# 中期答辩中英文逐页讲稿 · {title}", "",
            f"任选一种语言。按本机语音和下列指图留白，中文 {stamp(zh['seconds'])}，英文 {stamp(en['seconds'])}。时长来自合成语音排练，个人语速会有差异。", "",
            "打开同一份 PowerPoint，在「幻灯片放映 → 自定义幻灯片放映」选择 "+("Five-minute route。这条路线跳过第 6 页和第 8 页。" if short else "Full briefing。第 17 页结束主讲，随后按问题打开备份页。"), "",
            "时间为从开始算起的累计钟点，页码均对应主文件。", ""]
    ep = {p["page"]:p for p in en["pages"]}
    zp = {p["page"]:p for p in zh["pages"]}
    for row in rows:
        n = row["page"]
        if short and n not in ep:
            continue
        text += [f"## 第 {n:02d} 页　{row['title']}", ""]
        if n in ep:
            a,b = zp[n],ep[n]
            text += [f"中文 {stamp(a['start'])}–{stamp(a['end'])}　|　English {stamp(b['start'])}–{stamp(b['end'])}", ""]
            if a["pointing_seconds"] or b["pointing_seconds"]:
                text += [f"指图动作　{CUES[n]} 中文留 {a['pointing_seconds']} 秒，英文留 {b['pointing_seconds']} 秒。", ""]
        else:
            text += ["备份页，按评委提问使用。", ""]
        prefix = "short_" if short else ""
        text += ["**中文**", "",row[prefix+"zh"], "", "**English**", "",row[prefix+"en"],""]
    path.write_text("\n".join(text),encoding="utf-8")

def main():
    rows = json.loads((HERE/"talk.json").read_text(encoding="utf-8"))
    voices = json.loads((AUDIO/"voices.json").read_text(encoding="utf-8-sig"))
    data = {"method":"Measured PCM WAVE concatenation from local SAPI speech plus explicit timed visual cues. Single-language rehearsal, no student audio.", "voices":voices,"routes":{}}
    for lang in ("en","zh"):
        for route in ("full","short"):
            result = render_route(rows, lang, route)
            limits = (450,475) if route=="full" else (270,300)
            assert limits[0] <= result["seconds"] <= limits[1], (lang,route,result["seconds"])
            data["routes"][f"{lang}_{route}"] = result
    (OUT/"validation/rehearsal.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    for route,name in (("full","OCS_Midterm_CN_EN_Script.md"),("short","OCS_Midterm_5min_CN_EN.md")):
        write_script(rows,data,route,OUT/"training"/name)
    print({k:stamp(v["seconds"]) for k,v in data["routes"].items()})

if __name__ == "__main__":
    main()
