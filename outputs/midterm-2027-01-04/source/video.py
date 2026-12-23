"""Keep the original recording and update only its end slide to match this presentation."""
import imageio_ffmpeg,subprocess
from pathlib import Path
O=Path(__file__).resolve().parents[1]
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-i',str(O.parent/'midterm-ready/training/OCS_Demo.mp4'),
 '-loop','1','-framerate','30','-i',str(O/'previews/07.png'),'-filter_complex',
 '[0:v]trim=end_frame=1126,setpts=PTS-STARTPTS,setsar=1[a];[1:v]trim=end_frame=252,scale=1280:720,format=yuv420p,setsar=1,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]',
 '-map','[v]','-r','30','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(O/'show/OCS_Demo.mp4')],check=True)
