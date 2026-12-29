"""Offline checks for the Week 17 journal. Run with the project's local Python."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
APP = ROOT / "project/qa_system"
ARCHIVE = APP / "runtime/research/freezes/closing-v1"
PUBLIC = ROOT / "outputs/research/closing-experiment"
sys.path.insert(0, str(APP))

from ocs_qa.config import Settings
from ocs_qa.pipeline import SYSTEM
from ocs_qa.preprocessing import tokens, content_terms, lexical_coverage
from ocs_qa.study import canonical_hash, development_hash, load_questions


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


if not __debug__:
    raise RuntimeError("Run without -O so that checks are enabled.")

manifest = read(ARCHIVE / "manifest.json")
cal = read(ARCHIVE / "calibration.json")
items = load_questions(ARCHIVE / "questions.jsonl")
assert manifest == read(PUBLIC / "freeze_manifest.json")
assert canonical_hash(manifest) == read(PUBLIC / "formal_execution.json")["freeze_sha256"]
assert cal == read(PUBLIC / "calibration.json")
assert canonical_hash(cal) == manifest["calibration_sha256"]
files = manifest["code_sha256"]
changed = [k for k, v in files.items() if not (APP / k).is_file() or sha256((APP / k).read_bytes()).hexdigest() != v]
print("Changed or missing out of", len(files), changed)
print("Same system prompt", sha256(SYSTEM.encode()).hexdigest() == manifest["prompt_sha256"])
assert canonical_hash(items) == manifest["dataset_sha256"]
assert development_hash(items) == manifest["development_dataset_sha256"] == cal["development_dataset_sha256"]
assert len({q["question_id"] for q in items}) == len(items) == 100
counts = Counter((q["split"], q["answerable"]) for q in items)
assert counts == {("dev", True): 16, ("dev", False): 4, ("test", True): 64, ("test", False): 16}
dev, test = [{q["group_id"] for q in items if q["split"] == s} for s in ("dev", "test")]
assert all(dev | test) and dev.isdisjoint(test)
print("Freeze", canonical_hash(manifest))
print("Unique questions 100. Dev 16/4, test 64/16. Disjoint groups", len(dev), len(test))

selection = read(PUBLIC / "selection_evidence.json")
assert selection["development_only"] and selection == read(APP / "runtime/research/calibration/closing-v2/selected.selection.json")
weights = selection["weight_trials"]
priority = [0.50, 0.25, 0.75]
assert sorted(t["weight"] for t in weights) == sorted(priority)
best = min(weights, key=lambda t: (-t["recall_at_5"], -t["mrr_at_5"], priority.index(t["weight"])))
assert {(t["recall_at_5"], t["mrr_at_5"]) for t in weights} == {(1.0, 1.0)}
gates = selection["gate_trials"]
assert len(gates) == len({(t["min_coverage"], t["min_cosine"]) for t in gates}) == 12
gate = min(gates, key=lambda t: (-t["mean_passage_f1"], t["false_refusals"], -t["mean_precision"]))
assert cal["selected"] == dict(vector_weight=best["weight"], min_coverage=gate["min_coverage"],
                               min_cosine=gate["min_cosine"])
print("Recall@5 and MRR@5 all 1.00. Selected", cal["selected"], "mean passage F1", gate["mean_passage_f1"])

settings = Settings.load()
fields = ["chat_model", "embedding_model", "chunk_size", "chunk_overlap", "top_k", *cal["selected"]]
assert all(manifest["config"][k] == v for k, v in cal["selected"].items())
assert all(getattr(settings, k) == manifest["config"][k] for k in fields)
print("Matching local defaults", {k: getattr(settings, k) for k in fields})

query = "螺栓怎么拧紧？"
assert tokens(query) == ["螺栓", "怎么", "拧紧"]
assert content_terms(query) == {"螺栓", "拧紧"}
# Short constructed test phrase, not a quotation from the standard.
coverage = lexical_coverage(query, "螺栓缓慢施加紧固力矩")
assert coverage == 0.5
print("Tokens", tokens(query), "coverage terms", sorted(content_terms(query)), "example coverage", coverage)
