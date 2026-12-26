"""Compose screen footage, PDF charts and the English captions into a silent 720p working master."""
import os
from pathlib import Path
import subprocess
from hashlib import sha256
import json
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import pymupdf as fitz
import imageio_ffmpeg
from cues import HERE,SCENES,write,balanced

ROOT=HERE.parents[3]
BASE=HERE
WORK=ROOT/"project/qa_system/runtime/iteration-20261226/flash-video"
VIVA=BASE.parent/"defense/OCS_Viva_Flash_EN.pdf"
RATE=30
DRAFT=HERE/"OCS_Flash_Demo_EN_Visual_Draft.mp4"
FF=imageio_ffmpeg.get_ffmpeg_exe()
INK="#102E49"
TEAL="#006D6A"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def font(size,bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/calibri"+("b" if bold else "")+".ttf",size)


def top(sc):
    img=Image.new("RGB",(1280,54),INK)
    dr=ImageDraw.Draw(img)
    dr.rectangle((0,0,9,53),fill="#16B1AD")
    dr.text((35,24),sc["header"],font=font(31,True),fill="white",anchor="lm")
    dr.text((1248,24),sc["tag"].upper(),font=font(20,True),fill="#99E0D8",anchor="rm")
    assert dr.textlength(sc["header"],font=font(31,True))+dr.textlength(sc["tag"].upper(),font=font(20,True))<1190
    return np.array(img)


def bottom(en):
    img=Image.new("RGB",(1280,98),INK)
    dr=ImageDraw.Draw(img)
    lines=balanced(en,"EN")
    assert len(lines)<3
    for k,line in enumerate(lines):
        f=font(31)
        assert dr.textlength(line,font=f)<1190
        dr.text((640,(46 if len(lines)==1 else 27+36*k)),line,fill="#FFFFFF",anchor="mm",font=f)
    return np.array(img)


def still(source,pdf):
    if source=="title":
        img=Image.new("RGB",(1280,568),"#F7FAFC")
        dr=ImageDraw.Draw(img)
        dr.text((74,71),"SWJTU–LEEDS JOINT SCHOOL     /     ELEC3801",fill=TEAL,font=font(25,True))
        dr.rectangle((76,135,178,141),fill=TEAL)
        dr.multiline_text((74,178),"A Study on a Large-Model-Based Intelligent\nQuestion-Answering System for the\nOverhead Contact System Field",
                          fill=INK,font=font(56,True),spacing=12)
        dr.text((76,435),"Junkai Huang     ·     Leeds SID 201804121",font=font(29,True),fill=INK)
        dr.text((76,483),"Supervisor    Prof. Deqing Huang",font=font(26),fill="#425E77")
        return np.array(img)
    page=pdf[source-1]
    rect=fitz.Rect(0,62,960,488)
    pm=page.get_pixmap(matrix=fitz.Matrix(8/3,8/3),clip=rect)
    return np.array(Image.frombytes("RGB",(pm.width,pm.height),pm.samples).resize((1280,568),Image.Resampling.LANCZOS))


def jpg(path):
    return np.array(Image.open(path).convert("RGB"))


def main():
    seconds=write()
    capture=json.loads((WORK/"capture.json").read_text("utf8"))
    raw=WORK/capture["raw"]
    assert digest(raw)==capture["sha256"] and capture["external_requests"]==0
    assert digest(VIVA)==json.loads((VIVA.parent/"presentation_checks.json").read_text("utf8"))["OCS_Viva_Flash_EN"]["pdf_sha256"]
    cuts={x["name"]:x for x in capture["marks"]}
    assert len(cuts)==13
    assert capture["source_version"]==digest(ROOT/"project/qa_system/app.py")
    assert capture["pair_reader"]==digest(ROOT/"project/qa_system/ocs_qa/flash_archive.py")
    assert not any("Pro response" in s["tag"] for s in SCENES)
    cap=cv2.VideoCapture(str(raw))
    fps=cap.get(cv2.CAP_PROP_FPS)
    tmp=WORK/"output.mp4"
    args=[FF,"-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720",
          "-r",str(RATE),"-i","pipe:0","-an","-c:v","libx264","-threads","3","-crf","17",
          "-preset","veryfast","-maxrate","3200k","-bufsize","6400k","-g","60","-pix_fmt","yuv420p",
          "-movflags","+faststart","-metadata","title=OCS demonstration - visual review - personal audio pending",
          "-metadata","comment=Real local interface and archived Flash responses. Timing edited for explanation.",str(tmp)]
    process=subprocess.Popen(args,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    frame=np.empty((720,1280,3),dtype=np.uint8)
    output=0
    last=-1
    scenes=[]
    try:
        with fitz.open(VIVA) as pdf:
            for si,sc in enumerate(SCENES,1):
                source=sc["source"]
                duration=sc["duration"]
                live=source in cuts
                # Use continuous captured frames, then freeze on the final high-resolution screenshot.
                # Trim idle waiting when a real interaction exceeds five seconds.
                if live:
                    ref=cuts[source]
                    budget=max(.5,ref["end"]-ref["start"]-.78)
                    length=min(5.35,budget)
                    initial=ref["start"]+.04
                    plate=jpg(WORK/f"{source}.png")
                    assert plate.shape==(568,1280,3)
                else:
                    plate=still(source,pdf)
                    length=0
                frame[:54]=top(sc)
                offset=0
                for sec,en,_ in sc["lines"]:
                    frame[622:]=bottom(en)
                    for j in range(RATE*sec):
                        t=offset/RATE
                        if t<length:
                            needed=round((initial+budget*t/length)*fps)
                            while last<needed:
                                ok,recorded=cap.read()
                                assert ok,(source,needed,last)
                                last+=1
                            frame[54:622]=cv2.cvtColor(recorded,cv2.COLOR_BGR2RGB)
                        else:
                            frame[54:622]=plate
                        end=round(1280*(output+1)/(seconds*RATE))
                        frame[716:,:end]=(62,200,192)
                        frame[716:,end:]=(42,74,99)
                        process.stdin.write(memoryview(frame))
                        output+=1
                        offset+=1
                scenes.append(dict(start_s=sc["start"],duration_s=duration,source=source,heading=sc["header"],
                                   live_screen_s=round(length,2),tag=sc["tag"]))
                print(si,source,round(output/RATE,1),flush=True)
    finally:
        cap.release()
        process.stdin.close()
        code=process.wait(timeout=120)
    assert code==0 and output==RATE*seconds and tmp.stat().st_size<200000000
    tmp.replace(DRAFT)
    receipt=dict(sha256=digest(DRAFT),bytes=DRAFT.stat().st_size,source_sha256=digest(raw),
                 source_duration=capture["duration"],screen_events=len(cuts),live_api_calls=0,
                 app_sha256=capture["source_version"],pair_reader_sha256=capture["pair_reader"],
                 original_db_unchanged=capture["database_unchanged"],frames=output,duration=seconds,
                 scenes=scenes,viva_pdf_sha256=digest(VIVA),audio="None. Student narration required.",
                 privacy="Partial PDF line, restricted passage body masked, original records retained locally.")
    (BASE/"checks/video-build.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf8",newline="\n")
    print(receipt["bytes"],"bytes")


if __name__=="__main__":
    main()
