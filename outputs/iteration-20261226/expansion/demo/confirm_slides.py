"""Reconcile the film made before the 041 slide update against the final rendered deck."""
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import numpy as np
import pymupdf as fitz
from edit import BASE, ROOT, DRAFT, VIVA, digest, still


def main():
    checks=BASE/"checks"
    build=json.loads((checks/"video-build.json").read_text("utf8"))
    assert digest(DRAFT)==build["sha256"]
    pages=[s["source"] for s in build["scenes"] if isinstance(s["source"],int)]
    assert pages==[4,7,8,9,11,12,14,16,19] and 18 not in pages
    revised=digest(VIVA)
    if revised==build["viva_pdf_sha256"]:
        older=VIVA.read_bytes()
    else:
        address="efb13c4:"+VIVA.relative_to(ROOT).as_posix()
        older=subprocess.check_output(["git","show",address],cwd=ROOT)
    assert sha256(older).hexdigest()==build["viva_pdf_sha256"]
    with fitz.open(stream=older,filetype="pdf") as prev, fitz.open(VIVA) as doc:
        for n in pages:
            assert np.array_equal(still(n,prev),still(n,doc)),n
    result=dict(source_version=build["viva_pdf_sha256"],current_version=revised,
                slide_numbers=pages,all_nine_film_panels_pixel_identical=True,
                actual_041_sequence="Live application capture of the 26 December Flash first pair.",
                movie_sha256=build["sha256"])
    (checks/"slide-match.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")
    print(result)


if __name__=="__main__":
    main()
