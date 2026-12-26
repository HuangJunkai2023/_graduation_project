"""Local, non-student timing check. Keep synthetic speech outside the delivery packages."""
import json
import tempfile
from hashlib import sha256
from pathlib import Path
import wave

from win32com.client import Dispatch

HERE = Path(__file__).resolve().parent


def measure():
    rows = (HERE / "talk.txt").read_text("utf-8-sig").splitlines()[:8]
    texts = [line.split("|")[2] for line in rows]
    assert len(texts) == 8 and all(texts)
    seconds = []
    voice = Dispatch("SAPI.SpVoice")
    voice.Voice = next(v for v in voice.GetVoices() if "Zira" in v.GetDescription())
    voice.Rate = -2
    with tempfile.TemporaryDirectory() as tmp:
        for i, text in enumerate(texts, 1):
            filename = str(Path(tmp) / f"{i}.wav")
            stream = Dispatch("SAPI.SpFileStream")
            stream.Open(filename, 3)
            try:
                voice.AudioOutputStream = stream
                voice.Speak(text, 0)
            finally:
                stream.Close()
            with wave.open(filename, "rb") as wav:
                seconds.append(round(wav.getnframes() / wav.getframerate(), 2))
    result = dict(voice="SAPI Zira", rate=-2, seconds=seconds,
                  script_sha256=sha256("\n".join(texts).encode()).hexdigest(),
                  student_rehearsal=False)
    assert 0 < sum(seconds) < 300
    (HERE.parent / "validation" / "voice.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf8", newline="\n")
    print("Synthetic speech only", seconds, round(sum(seconds), 2))


if __name__ == "__main__":
    measure()
