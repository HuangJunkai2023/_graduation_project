"""Encode a classroom copy without the original PDF viewer, and a private local reference copy."""
import json
import re
import subprocess
from pathlib import Path
from hashlib import sha256

HERE=Path(__file__).resolve().parent
PACK=HERE.parent
RUNTIME=HERE.parents[2]/'project/qa_system/runtime'
WORK=RUNTIME/'midterm-review/video'
EXE=next((RUNTIME/'tooling/python-support/imageio_ffmpeg/binaries').glob('ffmpeg*.exe'))
meta=json.loads((WORK/'recording.json').read_text(encoding='utf8'))
raw=WORK/meta['path']
marks=meta['marks']
assert len(marks)==8 and [x['n'] for x in marks]==['01','01','02','02','03','03','04','04']
# Playwright starts capturing during navigation. Discard the initial loading skeleton.
start=marks[0]['seconds']+2.25
end=marks[5]['seconds']+5.5
assert end<marks[6]['seconds']-1
enc=['-an','-c:v','libx264','-threads','4','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart']
def encode(args):
    subprocess.run([str(EXE),'-y','-hide_banner','-loglevel','error',*map(str,args)],check=True)
def inspect(file):
    # Decode every frame, including the closing section. No live generation.
    out=subprocess.run([str(EXE),'-hide_banner','-v','info','-xerror','-i',str(file),'-f','null','-'],check=True,capture_output=True).stderr.decode('utf8','replace')
    assert '1280x720' in out and '30 fps' in out
    frames=int(re.findall(r'frame=\s*(\d+)',out)[-1])
    assert 45<=frames/30<=60
    return dict(seconds=round(frames/30,2),frames=frames,sha256=sha256(file.read_bytes()).hexdigest(),bytes=file.stat().st_size)
private=WORK/'本机演示含原页.mp4'
portable=PACK/'training/OCS_Demo.mp4'
encode(['-ss',start,'-i',raw,'-vf','fps=30',*enc,private])
graph=('[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,fps=30,setsar=1,format=yuv420p[v];'
       '[1:v]scale=1280:720:flags=lanczos,setsar=1,fps=30,format=yuv420p,trim=duration=8.4,setpts=PTS-STARTPTS[w];'
       '[v][w]concat=n=2:v=1:a=0,fps=30[out]')%(start,end)
encode(['-i',raw,'-loop','1','-framerate','30','-i',PACK/'previews/slide-09.png',
        '-filter_complex',graph,'-map','[out]',*enc,portable])
receipt={'capture':'Local Streamlit in Chromium. Missing edition lookup and two archived Pro outputs. Silent with burned-in bilingual captions. Last 8.4 seconds of classroom copy use slide 9. Local viewer recording is excluded from the kit.',
         'frame_size':[1280,720],'fps':30,'local_only':inspect(private),'classroom':inspect(portable)}
encode(['-i',portable,'-vf','fps=1/4,scale=480:-1,tile=3x4','-frames:v',1,WORK/'classroom.png'])
(PACK/'validation/demo_video.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(receipt)
