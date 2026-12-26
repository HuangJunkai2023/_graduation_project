"""Decode every frame and check cue times, section transitions, source matches and MP4 dimensions."""
import json
from io import BytesIO
import re
import subprocess
from pathlib import Path
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont
from cues import SCENES,HERE,stamp,balanced
from edit import WORK,DRAFT,BASE,RATE,FF,digest,top,bottom,jpg,still,VIVA
import pymupdf as fitz


def streams(file):
    meta=subprocess.run([FF,"-hide_banner","-i",str(file)],capture_output=True,encoding="utf8",errors="replace").stderr
    return [line.strip() for line in meta.splitlines() if "Stream #" in line]


def verify_cues(lang):
    blocks=(HERE/f"OCS_Flash_Demo_{lang}.srt").read_text("utf8").strip().split("\n\n")
    starts={}
    clock=0
    expected=[p for s in SCENES for p in s["lines"]]
    assert len(blocks)==len(expected)
    for i,(block,(length,en,cn)) in enumerate(zip(blocks,expected),1):
        index,time,*rows=block.splitlines()
        assert int(index)==i and 1<=len(rows)<=2 and time==stamp(clock)+" --> "+stamp(clock+length)
        assert rows==balanced(en if lang=="EN" else cn,lang)
        starts[clock*RATE]=en
        clock+=length
    return starts,clock


def ratio(a,b):
    return round(float(cv2.absdiff(a,b).mean()),3)


def verify():
    build=json.loads((BASE/"checks/video-build.json").read_text("utf8"))
    assert digest(DRAFT)==build["sha256"] and DRAFT.stat().st_size<=200000000
    assert len(streams(DRAFT))==1 and "h264" in streams(DRAFT)[0]
    frames,end=verify_cues("EN")
    assert verify_cues("CN")== (frames,end) and end==build["duration"]<=300
    with DRAFT.open("rb") as f:
        first=f.read(1024**2)
        assert 0<first.find(b"moov")<first.find(b"mdat")
    shot=WORK/"validation"
    shot.mkdir(exist_ok=True)
    cap=cv2.VideoCapture(str(DRAFT))
    assert cap.get(cv2.CAP_PROP_FRAME_WIDTH)==1280 and cap.get(cv2.CAP_PROP_FRAME_HEIGHT)==720
    assert cap.get(cv2.CAP_PROP_FPS)==RATE
    n=0
    states={p["start_s"]*RATE:(j,p)for j,p in enumerate(build["scenes"])}
    plate_diffs=[]
    subtitle_errors=[]
    movement={}
    sheet=None
    clips={}
    with fitz.open(VIVA) as pdf:
        while True:
            ok,frame=cap.read()
            if not ok:
                break
            if n in frames:
                strip=bottom(frames[n])
            if n in states:
                idx,scene=states[n]
                key=scene["source"]
                sc=SCENES[idx]
                plate=still(key,pdf) if key=="title" or isinstance(key,int) else jpg(WORK/f"{key}.png")
                expected_top=top(sc)
                finale=n+scene["duration_s"]*RATE-12
                previous=None
                if scene["live_screen_s"]>0:
                    movement[key]=0
            if n%10==0 or n==finale:
                rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                assert ratio(rgb[:54],expected_top)<5,(idx,n,"header")
                difference=ratio(rgb[622:716],strip[:94])
                if difference>5:
                    subtitle_errors.append((n,difference))
                assert rgb[54:622:12,::12].std()>10,(n,"blank")
                if n==finale:
                    delta=ratio(rgb[54:622],plate)
                    plate_diffs.append(delta)
                    assert delta<4.0,(idx,delta)
                    thumb=Image.fromarray(rgb).resize((416,234),Image.Resampling.LANCZOS)
                    clips[idx]=thumb
                    if scene["live_screen_s"]>0 and key!="home":
                        assert movement[key]>1,(key,"No motion")
                if scene["live_screen_s"]>0:
                    current=rgb[54:622:4,::4]
                    if previous is not None and ratio(current,previous)>.09:
                        movement[key]+=1
                    previous=current.copy()
            n+=1
    cap.release()
    assert n==end*RATE==build["frames"]
    assert not subtitle_errors and len(plate_diffs)==len(SCENES)
    for sheet in range(2):
        indexes=list(range(12*sheet,min(12*sheet+12,len(clips))))
        img=Image.new("RGB",(1280,251*((len(indexes)+2)//3)),"#E4E9ED")
        for j,k in enumerate(indexes):
            img.paste(clips[k],(8+(j%3)*424,8+251*(j//3)))
        img.save(HERE/f"scenes-{sheet+1}.jpg",quality=92,subsampling=0)
    result=dict(mp4_sha256=build["sha256"],decode="OpenCV continuous read through EOF",frames=n,
                seconds=end,fps=RATE,width=1280,height=720,codec="H.264",bytes=DRAFT.stat().st_size,
                silent=True,fast_start=True,matching_cues_per_language=len(frames),
                sampled_subtitle_errors=len(subtitle_errors),validated_scenes=len(clips),motion_samples=movement,
                max_image_error_255=max(plate_diffs),official_video_ready=False)
    print(result,flush=True)
    (BASE/"checks/video.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")


if __name__=="__main__":
    verify()
