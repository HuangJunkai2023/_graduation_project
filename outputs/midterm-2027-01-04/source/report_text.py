"""English content in the order of the five sections of SWJTU attachment 2."""
from report_figures import facts,verify
verify()

def sub(label):return ('sub',label)
def rates(arm):
    values=[]
    for key in ('recall_at_5','answer_correctness'):
        n,d=facts['arms'][arm][key]
        assert d==64
        values.append(f'{n}/{d} ({100*n/d:.1f}%)')
    return values

sections=[
[
sub('Checking a requirement against its source'),
'I developed a question-answering system for Chinese overhead contact system (OCS) standards. A reader can specify a standard and edition, ask a question in Chinese and open the cited page to check the answer. The system supports document study and consultation. Engineering approval and operational decisions fall outside its scope.',
'Figure 1 compares the evidence that two search methods returned for the same question. Question 041 asks how accurate the measuring instrument must be in a tightening test. Page 10 of TB/T 2074-2020 also gives a tolerance for assembly torque. Both passages concern torque, but the requirements apply to different objects.',
('figure','case',1,'Evidence retrieved for question 041 from TB/T 2074-2020, PDF page 10.'),
'In a December check, the extracted text also contained the character “士” where the page showed “±”. The revised interface withholds the disputed value and directs the reader to the page. Automatically replacing every occurrence could corrupt other passages.',
sub('Research questions'),
'The study examines three decisions in retrieval-augmented generation (RAG). Does combining keyword and semantic search improve evidence recall? Does restricting search to the requested edition reduce wrong-edition answers? Can an evidence threshold prevent unsupported answers while still answering questions that the documents resolve?'
],
[
sub('Implementation and schedule'),
'The proposal scheduled indexing for Week 11, integration for Week 16, the experimental freeze for Week 17 and evaluation for Week 20. The first run finished early. I have yet to check the provisional scores against the source pages.',
'The index covers 25 separately numbered documents from 15 files. One collection contributes 11 parts. SQLite stores 3,341 passages with their standard number, edition and source location. Each passage has a 1,024-dimensional BGE-M3 vector. The reader can follow a citation from the Streamlit interface back to the source.',
'The system resolves the standard and year before ranking passages. If the conversation mentions two standards and the reader asks about “that standard”, the revised interface asks which one they mean. The Evidence Gate then screens the top five passages. If none pass, the system declines to answer. Otherwise, DeepSeek drafts an answer and the application checks its citations and quantities.',
sub('Benchmark and experimental controls'),
'The development set contained 16 answerable and four unanswerable questions. The test set contained 64 and 16 respectively. Related questions stayed in the same set. The 20 development questions determined the retrieval weight and screening thresholds before testing.',
'On 12 November 2026, I froze the corpus, questions, prompts and model settings for the DeepSeek Flash evaluation. Each of the five configurations ran on the same 80 test questions. BM25, Dense and Hybrid shared both checks. Two further Hybrid runs disabled either the edition check or the Evidence Gate. All 400 first attempts entered the analysis, including nine citation failures. The archive keeps the nine retries separate.',
sub('Verification status'),
'On 26 December, 249 software tests passed both in the working project and in a fresh extraction on the same computer. A further 21 offline browser checks covered searches, follow-ups, source navigation and saved examples.',
'The same AI assistant drafted the questions and assigned preliminary grades with configuration labels hidden. Attempts shared a grade only when the frozen question, answer, claims, ordered source passages and response status matched exactly. This yielded 296 grading records for all 400 first attempts. Masking cannot remove bias shared by the question writer and grader. Scores remain provisional until manual review under the proposed rubric.'
],
[
sub('RQ1. Retrieval and answer quality'),
'BM25 ranked passages by keyword match and Dense by cosine similarity. Hybrid gave equal weight to the two normalised scores after all three candidate weights tied on the development set. Table 1 reports first attempts. The evaluation counts a retrieval hit when the reference passage appears in the top five before screening.',
('legend',1,'First attempts on the 64 answerable questions.'),
('table',[109,130,135],[['Method','Top-five hit','Fully correct answer']]+[[name,*rates(arm)] for arm,name in [('B1','B1   BM25'),('B2','B2   Dense'),('B3','B3   Hybrid')]]),
'BM25 had the highest recall. Hybrid gained 13 hits over Dense and lost one. Against BM25 it gained none and lost one. The paired differences were +18.75 percentage points versus Dense (95% interval +6.90 to +32.00) and −1.56 versus BM25 (−4.35 to 0.00), based on 2,000 bootstrap samples of 50 question groups.',
'Of the 61 Hybrid hits, 56 led to a fully correct answer. Five failed through omissions, invalid citations or confusion between devices. In question 008, evidence on other pages supported a correct answer despite a missed reference passage. This accounts for the 57 correct answers.',
sub('RQ2. Edition selection'),
'Disabling the year check while retaining the standard family (A1) left the wrong-edition count unchanged at 0/68. Each family had just one edition in the main collection, so two available editions never competed.',
'A separate BM25 comparison used eight topics from the 2010 and 2020 editions of TB/T 2073 and TB/T 2074. With the number and year attached to each excerpt, filtering raised first-place matches from 13/16 to 16/16. This comparison tested clause retrieval only.',
sub('RQ3. Evidence screening'),
'The gate retained a passage if term coverage reached 0.20 or raw cosine similarity reached 0.50. It saved four generation calls. With the gate disabled (A2), the prompt, citation checks and error handling remained in place.',
'Both settings handled 14/16 unanswerable questions appropriately, falsely refused 0/64 and produced one unsupported answer in 80 attempts. In question 050 all five passages passed, yet the answer applied a requirement to the wrong device. The gate reduced calls without reducing the observed error count.'
],
[
sub('Source verification and error analysis'),
'I plan to check all 100 reference decisions against the source material and manually score all 296 records using the same rubric, with configuration labels and prior grades hidden. I will document differences from the initial grades and their effect on the findings. I have seen the results, so this is a retrospective review by one reader.',
'The display replay covered 62 Hybrid outputs from answerable questions and two partial responses to ambiguous questions. The revised rules held 11 and one respectively. Nine had initial full credit. I will check those cases against the sources, including the sign in 041.',
'The older scans lack extractable text. I will keep the edition comparison at clause level unless I obtain usable, permitted copies. By Week 24 I will report the student review separately from the initial grades and document any changes to the conclusions.'
],
[
sub('Coverage and interpretation'),
'The 64 answerable questions draw on five PDFs. All specify the standard and year, 52 directly and 12 through earlier turns. In a separate December diagnostic, each of 12 facts had four query forms. For the 12 plain-language queries without an identifier, BM25, Dense and Hybrid found 2, 8 and 9 target passages respectively. These selected cases test retrieval only.',
'The cited passages supported 140 of the 141 claims in Hybrid answers. That measure overlooks missing facts. An answer can quote a correct passage and still omit the condition that determines when it applies. Whole-answer scoring therefore remains essential.',
'Initial rankings differed on 006 and 069. With rankings fixed, the gate kept 320/320 candidate passages on answerable questions and 28/50 on unanswerable ones. In four fixed-passage pairs, all eight questions passed, including four deliberately missing a required fact in the supplied text. The model declined two of those four. A draft giving length when asked for mass led to a later display check.'
]]
