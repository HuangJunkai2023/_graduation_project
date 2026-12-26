# A Study on a Large-Model-Based Intelligent Question-Answering System for the Overhead Contact System Field

Junkai Huang · SID 201804121 · Supervisor Prof. Deqing Huang

Abstract—A railway standards search can find the right page and still return a limit for the wrong device. This project built a Chinese overhead contact system (OCS) question-answering tool that links claims to source passages. Five configurations produced 400 first attempts. Among 64 answerable questions, BM25 located the specified evidence 62 times, dense retrieval 49 times and their weighted combination 61 times. On a separate set of 12 facts expressed four ways, the combination located 41 of 48 targets. Edition filtering stopped four missing-edition requests early. A relevance gate saved four generation calls but passed a device mismatch. These results separate passage location, answer support and the decision to answer. The assistant that prepared the benchmark also assessed the outputs. All judgements of answer quality remain provisional.

## I. Introduction

A reader asks how far a contact-wire shifting device must move. A second mechanism on the same page has a similar name and the same numerical boundary. One requirement includes the boundary and the other excludes it. A reader who checks only the file, page and number can still accept the wrong condition. This failure occurred in the prototype and motivates the distinction between finding evidence and using it correctly.

Retrieval-augmented generation (RAG) gives the model passages to consult [1]. Engineers have already used this approach with railway signalling specifications [2]. In the present task the reader also needs a Chinese standard identifier, a requested edition and an exact place to check the answer. The project investigates these decisions within a permitted collection. It does not determine regulatory applicability, certify engineering work or authorise operational decisions.

BM25 exploits shared terms [3]. Dense retrieval can find semantically related passages despite wording changes [4], [5]. A weighted combination can preserve evidence from either ranking [6]. A version-aware system can model document history [7], whereas this prototype restricts a search to a requested year. Relevance alone can leave a question underdetermined [8]. Checking whether each citation supports the claim is a separate task [9].

RQ1 asks whether Hybrid improves evidence recall over BM25 and Dense separately. RQ2 asks whether edition filtering reduces answers that rely on a non-requested edition. RQ3 asks whether an Evidence Gate reduces unsupported answers without excessive refusal. Each question has a control that changes the corresponding part of the pipeline.

## II. System Design and Implementation

### A. Corpus and traceability

The index contains 25 permitted standards and 3,341 text chunks, each paired with a vector. A source digest links each chunk to the original file. The importer records the document family, year, file page for a PDF or paragraph or table row for a DOCX. It segments text within these locations using a 600-character window and an 80-character overlap limit. SQLite stores the records for local lookup. The interface opens the matching PDF page after checking its file digest.

![source-path.png](../figures/source-path.png)

Fig. 1. The workflow records the first five candidates before the Evidence Gate. Source checks continue after generation.

Screening separated duplicate files, drafts and scan-only copies from usable editions. The collection met its size target but contained no family with two usable formal editions. The application therefore reports which edition it can search and asks for clarification when another standard or year remains possible. A follow-up can inherit one unambiguous scope. Dates alone cannot establish which standard governs a real installation.

### B. Ranking and the Evidence Gate

Chinese segmentation uses a shared domain dictionary. Identifiers and years constrain the candidate set before ranking. BM25 uses term frequencies and document length. Dense ranks cosine similarities from BAAI/bge-m3. Hybrid scores each candidate by (1 − w)B + wD. B and D are separately min–max normalised across eligible candidates for that query. A constant positive score maps to one and other constant scores to zero. A stable chunk identifier breaks ties.

The gate keeps a passage if it contains at least 20% of the distinct query content tokens or its raw cosine similarity is at least 0.50. The content tokens exclude the standard identifier and frozen stop words. Coverage for an empty set is zero. A high score can reflect a shared device name or test procedure even when a required condition is absent.

### C. Answer generation and source checks

The Streamlit interface starts with local BM25 lookup. Remote generation requires permission for each supplied source. DeepSeek Flash receives the question, resolved query and numbered evidence. It returns claims with quoted spans, a partial response or a statement that evidence is insufficient. A citation must refer to an admitted source and contain at least eight non-space characters in a continuous match. This mechanical check establishes the origin of text. Judging meaning still requires the device, units and conditions on the page.

Later revisions isolate the demonstration database from the frozen study, recheck permissions before remote use and log request identity without raw prompts. They also flag suspicious inequalities, unit changes, mismatched devices and damaged symbols. Section IV distinguishes replay of these later rules from the original evaluation.

## III. Experimental Design

### A. Benchmark and assessment

The development split contains 16 answerable and four unanswerable questions. The 80 test questions comprise 24 clause requests, 12 terminology items, 16 answerable edition requests, 12 follow-ups and 16 unanswerable cases. Related items share a group identifier. The latter 16 include four absent editions, four ambiguous requests and eight other questions outside the evidence. All 64 answerable items already specify a scope, 52 explicitly and 12 through previous turns. Their designated evidence comes from only five PDFs, with 39 items from two files.

The signed proposal specified manual checking. In this interim analysis, the same software assistant prepared the questions, reviewed the candidate passages and graded the outputs against the sources with configuration labels hidden. This departure can bias both the reference and its assessment. A later masked check of 48 outputs from 24 questions used the same type of assistance and does not provide independent validation.

The 400 first attempts map to 296 distinct grading records containing 534 claim decisions. Sharing required an identical question ID and snapshot, response status, answer, claims and ordered source identities, locations and text. Of these records, 240 represent one attempt and 56 represent more than one. Each record maps back to all its original slots for analysis. Grouping by question and answer text alone would have left just 229 records and could have hidden differences in evidence.

### B. Calibration and comparisons

Only the development split informed parameter selection. Weights 0.25, 0.50 and 0.75 all reached 1.00 for both Recall@5 and mean reciprocal rank at five (MRR@5) on the 16 answerable development items. The declared tie rule selected 0.50. Calibration also evaluated 12 threshold pairs using 152 passage labels. The study froze data, source vectors, code, prompts and model settings before the test. The protected run logs identify first attempts separately from recovery attempts.

The threshold grid crossed coverage values of 0.05, 0.10 and 0.20 with cosine values of 0.20, 0.30, 0.40 and 0.50. Selection maximised mean passage F1 across the three retrievers, then favoured fewer false refusals and higher precision. The chosen pair achieved mean passage F1 of 0.325 and mean precision of 0.194. A useful passage survived on every answerable development question, but the gate admitted many irrelevant passages.

B1 uses BM25, B2 Dense and B3 Hybrid. A1 changes only the edition rule of B3. It keeps the standard family but removes year, availability and edition-ambiguity checks. A2 bypasses the gate but retains the prompt, source validation and error handling. Each configuration receives the same 80 test questions. Generation uses temperature zero. The provider can still vary its output.

### C. Measures and uncertainty

Recall@5 credits a designated evidence match in the five pre-gate results. MRR@5 uses the reciprocal of its first rank and zero for a miss. Both use 64 answerable questions. A fully correct answer must include every required fact and respect the requested device, edition, quantity and conditions. Refusals and errors count as failures on these 64 items. Citation support judges each cited claim jointly against all of its citations.

The wrong-edition denominator includes all 68 unambiguous edition requests, even the four absent editions. Refusal recall counts justified non-answers among 16 unanswerable questions. Only prelabelled ambiguity can justify clarification. False refusal counts unwarranted non-answers among 64 answerable questions. A validation or API failure is an error. Unsupported-answer incidence counts any answer with at least one unsupported claim among all 80 items.

Paired bootstrap samples draw 50 question groups with replacement and carry the same sampled groups into every configuration. Each replicate recomputes pooled rates from their numerators and denominators. The reported limits are the 2.5th and 97.5th percentiles of 2,000 replicates using seed 3801. Intervals reflect question sampling only. They omit grading and model variation.

## IV. Performance Evaluation

### A. Retrieval and complete answers

TABLE I
First attempts on the 64 answerable items

| Arm | Hits@5 | MRR@5 | Correct | False stop |
| --- | --- | --- | --- | --- |
| B1 | 62/64 | 0.885 | 59/64 | 0/64 |
| B2 | 49/64 | 0.650 | 45/64 | 8/64 |
| B3 | 61/64 | 0.889 | 57/64 | 0/64 |
| A1 | 61/64 | 0.889 | 58/64 | 0/64 |
| A2 | 61/64 | 0.889 | 58/64 | 0/64 |

Relative to Dense, Hybrid found the designated passage on 13 additional questions and lost one. Relative to BM25 it lost one and gained none. Fig. 2 gives the paired differences. BM25 led the hit count, while Hybrid had a slightly higher MRR@5. The two metrics reward different properties of the ranked list.

![paired-recall.png](../figures/paired-recall.png)

Fig. 2. Differences in pre-gate Recall@5 for Hybrid minus each baseline. Bars show paired 95% intervals by question group.

Hybrid found the designated passage and received provisional full credit on 56 questions. Five more were hits without full credit, two were misses without full credit and one was a miss with full credit. In question 008 the answer used the installation and measurement details on file pages 8 and 14 of [10], although the designated passage was on page 6. Scoring a reference location can undercount usable evidence.

Question 050 shows the opposite risk. The answer included the requested wire-shifting device in clause 4.10.5 of [11] and then added a statement from clause 4.10.11.2 about a lifting and shifting device. Both passages mention 600 mm on file page 8. The first lower bound is inclusive, the second strict. Page and number agreement could not resolve this mismatch.

### B. Edition and evidence checks

TABLE II
Claim support, wrong editions, refusals and unsupported answers

| Arm | Support | Wrong ed. | Refusal | Unsupp. |
| --- | --- | --- | --- | --- |
| B1 | 135/135 | 0/68 | 14/16 | 0/80 |
| B2 | 105/107 | 0/68 | 15/16 | 2/80 |
| B3 | 140/141 | 0/68 | 14/16 | 1/80 |
| A1 | 138/139 | 0/68 | 14/16 | 1/80 |
| A2 | 136/137 | 0/68 | 14/16 | 1/80 |

Both B3 and A1 recorded zero wrong-edition answers. Among 64 available requests B3 answered 62 and A1 answered 63. B3 stopped all four missing-edition requests before generation. A1 made four additional calls and still supplied no answer to those requests. No test forced a choice between two indexed formal editions of one family. A zero paired interval here reflects the lack of observed events.

A separate local check used 16 selected clause excerpts from the 2010 and 2020 editions of TB/T 2073 and 2074. Eight targets changed between editions and eight were controls. BM25 ranked the target clause first in 13 of 16 searches when identifiers were included and 16 of 16 with filtering. With only clause numbers and bodies, these counts were 8 and 16, with eight unfiltered ties. The check isolates edition selection. It does not measure generated answers.

B3 kept all 320 candidate occurrences on answerable items. It removed 22 of 50 on unanswerable items and avoided four generation calls. B3 and A2 each showed one unsupported answer, 14 justified non-answers and no false refusal. Of 67 matched reconstructed inputs, 27 produced different answer strings. All three changes in complete-answer credit came from this matched subset. The net difference of one correct answer cannot be attributed to the gate.

### C. Additional controlled checks

After the main study, a separate protocol fixed 12 facts from four other documents, two DOCX and two PDF. Each fact was queried in technical and everyday Chinese with and without the standard identifier and year. The same query vector served Dense and Hybrid. There were 48 queries and 144 ranked lists. The unit of comparison remains the fact. The study used none of these purposively selected examples for tuning and are reported separately.

![query-conditions.png](../figures/query-conditions.png)

Fig. 3. Designated top-five hits among the same 12 facts per row. ID means the standard number and year. Rows share facts.

BM25, Dense and Hybrid located 29, 36 and 41 targets respectively. For everyday wording with no ID, Hybrid gained seven hits over BM25. Dense nevertheless had higher aggregate MRR@5 than Hybrid, 0.597 versus 0.590. Accepting additional mentions of the overload duration in [12] would add two BM25 hits and one Hybrid hit. Fig. 3 retains the locked targets. This illustrates the sensitivity of location recall to the reference set.

Four further pairs held a single passage fixed and changed the requested device, clause, condition or physical quantity. All eight candidates passed the gate. Each identical pair of B3 and A2 inputs shared one draft. The four insufficient cases distinguish rejection by the model from a later hold by the interface.

All four insufficient candidates crossed both thresholds. The model declined when the passage described a neighbouring clause or omitted the requested test condition. The interface held a response about the wrong device. For the last question, the passage specified a specimen length [12] and the reader asked for mass. The model gave the length. Its quoted text supported that fact, yet the answer did not address the question.

### D. Reliability and operating costs

All 400 first attempts remain in the analysis. Nine failed citation validation, including question 059 in all five configurations despite five retrieval hits. The November rejected drafts cannot identify the exact defect. In a later Flash run of this question one quote contained only five non-space characters. Five of nine separate recovery attempts displayed an answer. None replaced a first attempt.

B3 completed 78 of 80 items without execution or validation error and displayed 64 answers, including two partial responses to ambiguous questions. Its median retrieval, generation and total times were 340, 1,267 and 1,627 ms. Total p95 was 2,810 ms. The corresponding BM25 median total was 1,249 ms. These figures include early stops. Network conditions and provider changes limit transfer to another deployment.

A later 70-input comparison used the same archived prompts with Flash and V4 Pro. On the 64 answerable questions, 50 Flash outputs and 56 Pro outputs passed validation and shared at least eight contiguous non-space characters with a reference span at the same location. This proxy does not establish correctness. The new diagnostic links each request to a unique local call record. Its 56 embedding and eight generation requests consumed 1,436 and 4,819 tokens respectively, with no request failures. The separate 26 December calls cost an estimated CNY 0.006 at the published off-peak rates. The original GBP 50 budget had a review point at GBP 40. Request counts and estimated charges remain separate from provider invoices.

## V. Conclusion

### A. Achievement against objectives

O1 is partly met. The indexed collection contains 25 documents against a target of 20–30. It supports source inspection, but neither desired edition pair was searchable in full. A catalogue record and a scanned page establish different kinds of evidence. Counting either as a second indexed edition would have overstated the experiment.

O2 delivered an integrated local system. A user can ask a question, resolve an ambiguous follow-up, inspect the requested edition and return to the quoted page. O3 met the numerical split and freezing requirements. The manual review requirement remains open. A separate review tool hides the configuration and previous grade, preserves disputes and prevents an incomplete student review from becoming the new score set.

O4 completed the five comparisons. B3 reached 95.3% for recall, 89.1% for complete answers and 87.5% for refusal recall against planned thresholds of 80%. Its 99.3% claim support and 0% false refusal compare with a 90% minimum and 10% maximum. Only recall in this list can be computed directly from the fixed ranking and targets. The other comparisons depend on provisional judgements. Meeting a threshold on these records is insufficient evidence for deployment.

For RQ1 the hybrid gain over Dense did not extend to BM25 on the main benchmark. The wording study favours testing Hybrid for informal searches. Its 48 queries represent only twelve facts. Language style, question length and document choice also change the difficulty, so the larger gain cannot be assigned to vocabulary alone. RQ2 demonstrated earlier detection of absent editions but no reduction in observed wrong-edition answers. RQ3 showed a saving in generation calls without a measured reduction in unsupported answers. O5 remains in progress. Personal review, approved Portfolio evidence, the narrated video and scheduled course activities must be confirmed separately.

The missing edition pairs set the strongest limit on the conclusions. Zero observed errors in both arms cannot show that both would remain error-free when two relevant editions compete. Similarly, label masking reduces the opportunity to favour an arm but cannot remove a shared misconception in question writing and grading. A student reviewing the records can find mistakes and document disagreements. It cannot supply inter-rater agreement.

### B. Significant technical achievement

The most useful contribution is a trace from a question to the ranked passages, admitted evidence, quoted claim and actual file location. This trace distinguishes an alternate source in 008 from a wrong object in 050 and a citation failure in 059. Those failures require different interventions. Training a larger model or adding more passages would not directly fix a misplaced comparator or an overly narrow reference set.

### C. Priorities for further work

The first priority is source review of all 100 questions and 296 answer records. Where a rubric exceeds the wording of the question, keep the frozen score and report a separate sensitivity analysis. The next experiment needs authorised, searchable edition pairs and questions written independently of the indexed text. Repeated generation on identical prompts would help estimate residual variation. A railway specialist could then challenge both the question and the accepted source.

### D. Reflection

Question 051 exposed a weakness in the assessment. It asks for a speed range. The frozen rubric also demands smooth running without vibration or creeping. All five answers lost credit for omitting that condition. Crediting the range alone would change B3 from 57 to 58 correct and each comparator by the same one item. The ranking would survive but the headline score would change. A better design would test each necessary condition explicitly before freezing the question.

A second lesson concerns conservative validation. File page 10 of [10] distinguishes an instrument’s precision from an assembly tolerance. Its extracted text also corrupts a plus-or-minus sign. Guessing the symbol would hide uncertainty. Applying a stricter display check to 64 archived Hybrid answers held 12, nine previously judged correct. The interface therefore points back to the page and explains the hold. The later mass check caught the observed length error on replay, but that example helped design the rule and cannot establish its general performance.

The design also underestimated the effect of timing. The main experiment predated the stricter checks. Replacing the original failure cases with recovered answers would make the demonstration look better while weakening the comparison. Separating the original results, later diagnostics and demonstration code preserves the reason for each change. A future study should collect a unique request identifier from the first run and retain rejected drafts under an explicit data policy.

The practical choice depends on the reader. Exact identifiers make local BM25 attractive for cost, privacy and latency. Informal queries make the vector option worth offering. Avoiding unnecessary calls reduces external processing, although no energy measurement supports a carbon estimate. Text labels accompany colour. In an automated Chrome check, the paired cases were reachable from the active tab by keyboard. Their controls fitted widths of 768 and 1,024 pixels. Reading difficulty and assistive technology still require user testing.

TABLE III
Evidence for the sixteen learning outcomes

| Outcome | Focus | Evidence |
| --- | --- | --- |
| LO1 | Apply principles | II-B explains similarity, token coverage and score normalisation. |
| LO2 | Analyse problems | IV-A separates a location miss from a device mismatch. |
| LO3 | Computation | III-C and Fig. 2 describe paired group resampling. |
| LO4 | Evaluate literature | I links railway search, versioning and evidence sufficiency [2], [7], [8]. |
| LO5 | Design constraints | II-A records which source formats and editions can be indexed. |
| LO6 | Systems approach | Fig. 1 joins indexing, retrieval, generation and traceability. |
| LO7 | Wider impacts | V-D weighs local lookup against remote computation. |
| LO8 | Ethical concerns | III-A discloses the common origin of items and provisional grades. |
| LO9 | Manage risk | IV-B and V-A identify the missing edition comparison. |
| LO10 | Security risks | II-C limits remote use and separates the protected study. |
| LO11 | Inclusion and EDI | V-D tests keyboard selection and two viewport widths. |
| LO12 | Practical skills | IV-D measures latency and tracks failures through recovery. |
| LO13 | Technologies | II-A and II-C connect PDF, DOCX, SQLite and Streamlit. |
| LO14 | Management | III-B fixes the test plan. IV-D tracks calls and cost exposure. |
| LO15 | Communication | Fig. 3 explains wording effects with matched questions. |
| LO16 | Ongoing learning | V-D explains the rubric and display revisions after error analysis. |

## Acknowledgment

Prof. Deqing Huang supervised the project. The records attribute software development assistance, benchmark preparation, preliminary grading and draft preparation to Codex. Access to source material follows the project permission record. Neither independent expert validation nor institutional endorsement is implied.

## References

[1] P. Lewis et al., “Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,” in Advances in Neural Information Processing Systems, vol. 33, pp. 9459–9474, 2020.

[2] A. G. Russo et al., “Retrieval-Augmented Generation to Support Railways Engineering Tasks: A Case Study,” arXiv:2607.01244v2, 2026, preprint.

[3] S. Robertson and H. Zaragoza, “The Probabilistic Relevance Framework: BM25 and Beyond,” Found. Trends Inf. Retr., vol. 3, no. 4, pp. 333–389, 2009, doi: 10.1561/1500000019.

[4] V. Karpukhin et al., “Dense Passage Retrieval for Open-Domain Question Answering,” in Proc. EMNLP, 2020, pp. 6769–6781, doi: 10.18653/v1/2020.emnlp-main.550.

[5] J. Chen et al., “M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation,” in Findings of ACL, 2024, doi: 10.18653/v1/2024.findings-acl.137.

[6] S. Bruch, S. Gai, and A. Ingber, “An Analysis of Fusion Functions for Hybrid Retrieval,” ACM Trans. Inf. Syst., vol. 42, no. 1, Art. 20, 2024, doi: 10.1145/3596512.

[7] L. Stuhlmann, K. Mathitharan, D. Huwiler, K. Stockinger, and J. Fürst, “VersionRAG: Version-Aware Retrieval-Augmented Generation for Evolving Documents,” arXiv:2510.08109v2, 2026, preprint.

[8] H. Joren et al., “Sufficient Context: A New Lens on Retrieval Augmented Generation Systems,” in Proc. ICLR, 2025, arXiv:2411.06037v3.

[9] T. Gao, H. Yen, J. Yu, and D. Chen, “Enabling Large Language Models to Generate Text with Citations,” in Proc. EMNLP, 2023, pp. 6465–6488, doi: 10.18653/v1/2023.emnlp-main.398.

[10] National Railway Administration of the People’s Republic of China, TB/T 2074–2020, Test Methods of Fittings for Overhead Contact System in Electrification Railway, 2020, in Chinese.

[11] National Railway Administration of the People’s Republic of China, TB/T 2180–2018, Overhead Catenary Inspection and Maintenance Vehicle for Electrification Railway, 2018, in Chinese.

[12] National Railway Administration of the People’s Republic of China, TB/T 2809–2017, Copper and Copper Alloy Contact Wires for Electric Railway, 2017, in Chinese.
