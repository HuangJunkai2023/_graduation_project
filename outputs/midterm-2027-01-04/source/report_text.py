"""Contents of the five official sections. Section III has two continuation rows."""
from report_figures import verify
cat=verify()
def figure(key,no,caption):return ('figure',key,no,caption)
def table(widths,rows):return ('table',widths,rows)
def sub(text):return ('sub',text)
def legend(no,text):return ('legend',no,text)
sections=[
[
sub('A traceable answer to a standards question'),
'The system helps readers consult Chinese overhead contact system (OCS) standards. In Figure 1, a reader asks how to apply torque and what to inspect. The answer describes the test and links to the supporting passage in the requested edition. The reader can open the original page before relying on the wording.',
figure('003',1,'A saved DeepSeek V4 Pro response to item 003. The citation opens TB/T 2074-2020, PDF page 6. The interface shows the original Chinese query and answer.'),
sub('How the system selects evidence'),
'The retrieval-augmented generation (RAG) pipeline retains the document number, edition and page or table location for each passage. It checks the requested edition before ranking, screens candidate passages before generation and checks quotations and quantities afterwards.',
figure('flow',2,'Indexing runs left to right. A query follows the lower row from right to left. Either ambiguity or weak evidence can interrupt the answer.'),
'The study asks three questions. Can Hybrid find more targets than BM25 or Dense? Does checking the year prevent wrong-edition answers? Can evidence screening reduce unsupported claims without rejecting answerable questions?'
],
[
sub('Progress against the proposal'),
'The working index contains 25 documents from 15 source files, including 11 separately numbered parts from one collection. SQLite stores 3,341 passages with source locations. Each passage has a corresponding 1,024-dimensional BGE-M3 vector for semantic search.',
figure('schedule',3,'Milestones in the signed proposal. The first evaluation ran ahead of schedule. Independent review remains outstanding.'),
'On 12 November 2026, the project froze the questions, corpus, prompts and model settings for an early evaluation with DeepSeek Flash. On 23 December, 145 software tests passed in an isolated copy. A further 14 browser checks exercised local search, follow-up questions, source navigation and archived responses without external model calls.',
sub('Benchmark and controlled comparisons'),
'Twenty development questions guided parameter selection. Sixteen were answerable and four were unanswerable. The test set contained 64 and 16 respectively. Related questions stayed together, with no group shared between sets. Six development groups and 50 test groups accounted for all 100 questions.',
legend(1,'Five configurations applied to the same 80 test questions.'),
table([45,85,75,62,113],[['Run','Retrieval','Year check','Gate','Comparison'],['B1','BM25','On','On','Lexical baseline'],['B2','Dense','On','On','Vector baseline'],['B3','Hybrid','On','On','Combined scores'],['A1','Hybrid','Off','On','Edition filtering'],['A2','Hybrid','On','Off','Evidence screening']]),
'A1 retains the standard family while disabling the year and availability checks. A2 retains the prompt, citation checks and error handling. The primary analysis includes all 400 first attempts, including nine citation failures. Nine recovery attempts remain separate.',
sub('Scoring and independence'),
'A single software assistant prepared the questions and assigned grades with configuration names hidden. The evaluation mapped 296 distinct scoring records back to the 400 first attempts. The scores are provisional pending independent review, a departure from the original manual review plan. The archive retains the ranked passages, generated answers, timings and failure codes so that each comparison can be reconstructed.'
],
[
sub('RQ1    Did Hybrid retrieve more of the required evidence?'),
'BM25 ranks passages by keyword matches. Dense uses cosine similarity between question and passage vectors. Hybrid combines the two scores after separate min–max scaling within the selected scope. The score is (1 − w)B + wD, where B and D denote the scaled scores.',
'Weights of 0.25, 0.50 and 0.75 tied on the development set for both Recall@5 and mean reciprocal rank at five. The predefined tie rule selected 0.50. A retrieval hit requires the reference passage to appear among the first five results before screening.',
figure('results',4,'First attempts on 64 answerable questions. Retrieval measures passage matches. Answer scoring also checks the required facts, units and conditions.'),
legend(2,'Retrieval hits by question type. All three methods used the same questions.'),
table([118,60,67,67,68],[['Question type','Items','BM25','Dense','Hybrid']]+[[name, str(cat['B1'][k][0])]+[str(cat[a][k][1]) for a in ('B1','B2','B3')] for name,k in zip(['Terminology','Clause lookup','Edition request','Follow-up'],['term','clause','edition','follow_up'])]),
'Hybrid gained 13 hits and lost one against Dense. Clause lookups accounted for six of the 12 net gains. Against BM25, Hybrid gained none and lost one. The paired differences were +18.75 percentage points versus Dense (95% interval +6.90 to +32.00) and −1.56 versus BM25 (−4.35 to 0.00). The bootstrap resampled 50 question groups 2,000 times with seed 3801.',
sub('Why a retrieval hit can still lead to an incorrect answer'),
'Hybrid produced 57 complete answers (89.1%). Of 61 hits, 56 led to a complete answer. Two answers omitted facts, two failed citation checks and one mixed up devices. In item 008, the system missed the reference definition but found sufficient evidence on two other pages. This explains why 61 hits and 57 correct answers overlap on only 56 questions.',
'The error in item 050 also explains the difference between answer and citation metrics. The reference passages supported 140 of 141 cited claims (99.3%). Missing facts and failed citations still count against whole-answer correctness.'
],
[
sub('RQ2    Which edition ranked first?'),
'B3 and A1 each returned zero wrong-edition answers in 68 requests with a specified edition. The corpus contained the requested edition for 64 questions and lacked it for four. With only one edition per family, the main experiment could not test competition between two available editions.',
'An exploratory BM25 check paired eight topics from the 2010 and 2020 editions of TB/T 2073 and TB/T 2074. For example, clause 3.8 of TB/T 2074 describes transmission efficiency in 2010 and dropper fatigue in 2020. The query changed only the year within each pair.',
figure('editions',5,'First-ranked clause and edition for eight topics (A–H). The three misses involved component lists (A), braking distance (B) and the title of clause 3.8 (E).'),
'With the standard number and year in every excerpt, the filter raised first-place matches from 13/16 to 16/16. All three corrections involved changed provisions. The check used selected excerpts and stopped at retrieval. Its result cannot establish a reduction in wrong-edition answers.',
sub('RQ3    Did screening prevent unsupported answers?'),
'The Evidence Gate keeps a passage when term coverage reaches 0.20 or raw cosine similarity reaches 0.50. The development comparison considered 12 threshold pairs. Replaying the rule on fixed candidate lists retained all 320 passages for answerable questions.',
figure('gate',6,'Screening the 50 candidate occurrences for unanswerable questions. “Terms” and “Cosine” indicate that only that criterion passed.'),
'Four questions lost every candidate and skipped generation. Yet B3 and A2 each handled 14/16 unanswerable questions appropriately, falsely refused 0/64 and gave one unsupported answer in 80. In item 050, all five passages passed, but the answer transferred a requirement to the wrong device. Screening saved four calls without reducing the observed error count. The original rankings differed on items 006 and 069, so the fixed-list replay isolates only the selection step.'
],
[
sub('What the source page revealed in item 041'),
'The question asks for the accuracy of the torque instrument in a tightening test. PDF page 10 of TB/T 2074-2020 contains two plausible answers to a keyword search. Dense returned an assembly tolerance in N·m. Hybrid retrieved clause 5.6.2, which states instrument accuracy as a percentage. The distinction depends on the object and unit as well as the location.',
figure('041',7,'Archived V4 Pro response to item 041. The interface withholds the answer and offers the original page because it cannot verify the quantity against the extracted text.'),
'The December replay revealed a separate extraction fault. The text layer replaced the plus-or-minus sign with the Chinese character “士”. An automatic substitution could alter genuine text, so the interface flags the discrepancy for inspection.',
sub('Does a different model cite the expected passage more often?'),
'On 12 December the project replayed 70 fixed inputs with Flash and V4 Pro. A match required the same file and location and at least eight consecutive matching characters after removing whitespace. Six unanswerable inputs were outside the quotation metric.',
figure('replay',8,'Each cell represents one of the 64 answerable questions. Flash matched 50 target quotations and V4 Pro matched 56. Both missed the same eight targets.'),
'Across 70 requests per model, median generation time rose from 1.24 s to 2.01 s. V4 Pro therefore returned six additional quotation matches at higher latency. A quotation can omit a condition or apply to a different device. Complete answers require a separate assessment. These December observations leave the November scores unchanged.'
],
[
sub('Verification before the final report'),
'The next step is to arrange independent review of 20 selected cases. An authorised reader will first identify the required facts from the question and original page, then inspect the anonymous answer. The comparison will retain the initial grade, any disagreement and its reason. Item 051 will test whether the operating condition belongs in an answer about a speed range.',
'For the edition study, I will check transcription quality and permissions before comparing complete answers across two editions. If suitable source files remain unavailable, I will limit the claim to clause retrieval. By Week 24, the report and demonstration will separate the frozen evaluation from later interface changes.',
'For the device error in item 050, I will vary one condition at a time while keeping the quoted passage fixed. I will record both unsupported claims that pass and legitimate answers that the checks reject.'
],
[
sub('Scope, interpretation and follow-up questions'),
'The 64 answerable questions cover only five PDFs. Fifty-two specify the standard and year directly, while twelve inherit them from earlier turns. Open searches across the full collection may behave differently. The targeted review can expose scoring disagreements but cannot estimate their prevalence across the whole corpus.',
figure('079',9,'Local follow-up check based on item 079. After two standards appear in the conversation, the reader must choose which one “that standard” refers to.'),
'In the earlier run, the system selected one standard without asking. The revised interface resumes the question after the reader chooses. If the evidence is still insufficient, it stops. Selecting a standard resolves the reference but leaves the applicability of the clause to be checked. The system supports document study and consultation, with certification and operational decisions outside its scope.'
]]
headings=['System overview','Project milestones','Retrieval comparison','Edition and evidence checks','Source verification','Next steps','Limitations']
