"""Media plumbing test using disposable, non-speech noise and silence only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from mix import SECONDS,run,mix,digest,audio_stats


def main():
    with TemporaryDirectory() as directory:
        where=Path(directory)
        recording=where/"test-only.webm"
        silence=where/"silence.wav"
        output=where/"fixture.mp4"
        run(["-f","lavfi","-i","anullsrc=channel_layout=mono:sample_rate=16000","-t",SECONDS,silence])
        try:
            audio_stats(silence)
        except ValueError as exc:
            assert "过轻" in str(exc)
        else:
            raise AssertionError("Silence accepted")
        run(["-f","lavfi","-i",f"anoisesrc=r=16000:color=white:amplitude=0.02:duration={SECONDS}:seed=3801",
             "-c:a","libopus","-b:a","40k",recording])
        r=mix(recording,output)
        assert output.stat().st_size<200000000 and digest(output)==r["review_copy_sha256"]
        try:
            mix(recording,output)
        except FileExistsError:
            pass
        else:
            raise AssertionError("Overwrote output")
        print("Disposable non-speech fixture",r["output_audio"],"silence blocked, overwrite blocked")


if __name__=="__main__":
    main()
