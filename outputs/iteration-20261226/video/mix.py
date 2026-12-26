"""Add a student-supplied recording locally. No speech synthesis, no upload, no fall-back voice."""
import argparse
from pathlib import Path
from hashlib import sha256
import json
from tempfile import TemporaryDirectory
from datetime import datetime
import subprocess

import numpy as np
import imageio_ffmpeg

HERE=Path(__file__).resolve().parent
DRAFT=HERE/"OCS_Demo_EN_Visual_Draft.mp4"
FF=imageio_ffmpeg.get_ffmpeg_exe()
ROOT=HERE.parents[2]
OUT=ROOT/"project/qa_system/runtime/submission/"
SECONDS=267


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def run(args):
    r=subprocess.run([FF,"-hide_banner","-loglevel","error","-nostdin","-xerror",*map(str,args)],
                     capture_output=True,timeout=200)
    if r.returncode:
        raise ValueError("媒体处理失败，请检查输入音频。"+r.stderr.decode("utf8","replace")[-360:])
    return r.stdout


def audio_stats(file):
    blob=run(["-i",file,"-map","0:a:0","-ac",1,"-ar",16000,"-f","s16le","pipe:1"])
    pcm=np.frombuffer(blob,dtype="<i2")
    length=len(pcm)/16000
    if not SECONDS-1.5<=length<=SECONDS+1.5:
        raise ValueError(f"音轨长 {length:.2f} 秒。视频长 {SECONDS} 秒。请先检查录音起点、是否中断及尾部。")
    samples=pcm[:int(length)*16000].reshape(-1,16000).astype(float)/32768.
    loudness=np.sqrt(np.mean(samples*samples,axis=1))
    heard=int((loudness>.001).sum())
    if heard<SECONDS*.50:
        raise ValueError("大部分时间的录音缺失或过轻。请检查输入设备并重新录制。")
    if length>SECONDS+.10 and np.max(np.abs(pcm[int((SECONDS+.08)*16000):].astype(float)))>500:
        raise ValueError("视频结束后仍有明显声音。请检查尾句，避免截断。")
    return dict(seconds=round(length,3),audible_seconds=heard,
                clipped_fraction=float(np.mean(np.abs(samples)>.999)))


def mix(source,destination):
    if not source.is_file() or source.resolve()==DRAFT.resolve():
        raise ValueError("请选择本人实际录音。")
    proof=HERE.parent/"checks/video.json"
    if proof.is_file() and digest(DRAFT)!=json.loads(proof.read_text("utf8"))["mp4_sha256"]:
        raise ValueError("画面母版与验证文件不一致。")
    if destination.exists() or destination.with_suffix(".json").exists():
        raise FileExistsError("输出文件已存在，请保留原件。")
    raw=audio_stats(source)
    destination.parent.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(dir=destination.parent) as tmp:
        mixed=Path(tmp)/"narrated.mp4"
        run(["-i",DRAFT,"-i",source,"-map","0:v:0","-map","1:a:0","-map_metadata","-1",
             "-c:v","copy","-af",f"aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11,apad,atrim=duration={SECONDS}",
             "-ac","1","-ar","48000","-c:a","aac","-b:a","144k","-movflags","+faststart",mixed])
        stats=audio_stats(mixed)
        if abs(stats["seconds"]-SECONDS)>.10 or mixed.stat().st_size>200000000:
            raise ValueError("合成后的音轨时长或文件大小不符合交付条件。")
        run(["-i",mixed,"-map","0:v:0","-map","0:a:0","-f","null","-"])
        receipt=dict(source_sha256=digest(source),visual_sha256=digest(DRAFT),review_copy_sha256=digest(mixed),
                     input_audio=raw,output_audio=stats,bytes=mixed.stat().st_size,
                     status="Local narrated copy for owner playback. Voice identity, synchronisation, rights and access require personal verification.")
        with destination.open("xb") as fp:
            fp.write(mixed.read_bytes())
        with destination.with_suffix(".json").open("x",encoding="utf8") as fp:
            json.dump(receipt,fp,indent=2)
        return receipt


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("student_recording",type=Path)
    file=parser.parse_args().student_recording.resolve()
    dest=OUT/("OCS_Demo_EN_narrated_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".mp4")
    try:
        stats=mix(file,dest)
    except (OSError,ValueError) as error:
        raise SystemExit(str(error))
    print("合成完成。请本人完整试听并核对时间、声音、原文展示许可和字幕。",dest)
    print(stats["output_audio"])


if __name__=="__main__":
    main()
