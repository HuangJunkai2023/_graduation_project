# Supplemental protocol, 26 December 2026

This is a post-hoc diagnostic after the November study. The 400 first slots, the 296 masked judgements and their denominators stay fixed. The assistant selected the anchors by reading the local DOCX paragraphs and PDF pages. There is no independent annotator. A previous BM25 probe used different pages in these same four documents. The new items are purposive, not an unseen population sample.

## A. Where can the system find a fact?

Freeze design.py, the question strings, single-source targets, settings, index fingerprints and runner before the first query. F01–F12 use three anchors in each of two DOCX and two PDF documents. Each fact crosses a technical or conversational wording with a standard number and year present or both absent. Both wordings seek the same answer. F11 accepts both overlapping chunks covering the same sentence. No unlisted alternative will be credited in the primary diagnostic. Check for other supporting locations after scoring and discuss them separately.

Run BM25, Dense and Hybrid over the existing index. Use top five before any gate. BM25 excludes zero matches. Reuse the same BGE-M3 vector per question for the two vector modes. Keep the frozen 0.50 fusion weight, normalisation, tokeniser and tie break. Restriction by standard and year applies only where requested. There are 12 facts, 48 queries and 144 ranks. Report hits and mean reciprocal rank truncated at five in each 12-fact cell. A miss scores zero. Show each paired change and distinguish execution failure from a genuine miss. Treat the fact as the unit of dependence. No retuning, significance claim or generated-answer comparison. Damaged text is searchable as indexed. A hit locates the designated passage even when a symbol must be checked on the page.

## B. What would count as edition evidence?

Reserve one changed and one matching topic in each of TB/T 2073 and TB/T 2074, both 2010 and 2020. The manifest uses A, C, E and G in the pre-existing clause plan, eight requests under B3 and A1. Full generation requires verifiable, permitted, machine-readable originals of both editions in both families, including rights for model processing. A1 keeps the family scope. Do not upload or OCR scan-only material. Keep this extension blocked until the inputs are eligible and a new study instance is frozen.

Meanwhile re-execute the existing local BM25 top-one diagnostic using all 16 transcribed targets. Report the identifier-prefix and body-only settings, ties and reversed input order. These are clause lookups. No generated wrong-edition rate is inferred.

## C. Does a related passage suffice?

Freeze four indexed chunks and two queries per chunk. One question can be answered from it, the other changes the device, adjacent clause, condition or quantity. S and I denote intended sufficiency relative to that single chunk only. No search performance is measured in this arm. Feed each fixed single candidate to the B3 and A2 decision rules with the original scope. The gate accepts coverage ≥ 0.20 or unnormalised cosine ≥ 0.50. A2 bypasses just the gate. If both rules pass, reuse the identical model draft and validation. If only A2 passes, make one call and log the B3 early stop separately. Record all 16 decisions, at most eight model calls. A shared response cannot measure run-to-run variation.

Keep DeepSeek Flash, non-thinking mode, temperature zero, JSON and the same prompt, source check and output budget for both. Preserve both the archived validator and the revised display check as separate annotations. Report retention by S/I, model refusals, new display holds and paired differences. Assistant inspection of drafts is provisional. A refusal from the model must not be credited to a gate that admitted the input. Do not claim elimination of hallucinations or independent human confirmation.

## Integrity and cost

Check all source digests, the frozen query settings and manifest, the approved cloud flag and original permission declaration. Keep every raw input, vector, model response, log and private reviewer file under ignored runtime. The committed receipt includes hashes, target IDs, ranks, gate signals, statuses and token totals only. No API keys, account balances or copied standard text. Existing first results are read-only. Lock each request before dispatch and never silently replace a failure or uncertain interruption. Separate approved diagnostics from the original £50 design and £40 review point. The new workload is bounded by design, including at most 56 query embeddings and eight single-passage chat requests on first execution. The connectivity probe uses a separate ledger. Record billed-token estimates separately from any account balance delta.
