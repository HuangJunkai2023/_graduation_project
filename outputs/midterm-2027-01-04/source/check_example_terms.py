"""Verify the Q041 example against the read-only local corpus using the project interpreter."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys


QA = Path(__file__).resolve().parents[3] / "project/qa_system"
R = QA / "runtime/research"
sys.path.insert(0, str(QA))
from ocs_qa.preprocessing import tokens
from ocs_qa.study import corpus_fingerprint


class FrozenIndex:
    def connect(self):
        return sqlite3.connect((R / "kb.sqlite3").as_uri() + "?mode=ro", uri=True)


def verify():
    manifest = json.loads((R / "freezes/closing-v1/manifest.json").read_text(encoding="utf8"))
    for name in ("ocs_qa/preprocessing.py", "ocs_qa/resources/domain_words.txt"):
        assert sha256((QA / name).read_bytes()).hexdigest() == manifest["code_sha256"][name]
    index = FrozenIndex()
    assert corpus_fingerprint(index) == manifest["corpus_sha256"]
    count = Counter()
    with index.connect() as db:
        assert db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 3341
        for (payload,) in db.execute("SELECT payload FROM chunks"):
            # BM25 document frequency counts each term at most once per passage.
            count.update(set(tokens(json.loads(payload)["text"])))
    assert count["精度"] == 9 and count["试验"] == 467
    record = next(x for x in map(json.loads, (R / "results/B3.jsonl").read_text(encoding="utf8").splitlines())
                  if x["question_id"] == "test-041")
    for line in (record["result"]["question"], record["result"]["retrieved_sources"][0]["text"]):
        assert {"精度", "试验"} <= set(tokens(line))
    print("Q041 in 3,341 indexed passages: 精度 9, 试验 467. Both terms occur in the question and the top Hybrid passage.")


if __name__ == "__main__":
    verify()
