"""Revise the English student sections of the SWJTU Annex 2 report, preserving the form."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET

G = Path(__file__).resolve().parents[1]
BASE = G / 'school/5.2023115799_黄俊凯_中期检查报告.docx'
OUT = G / 'supervisor-review' / BASE.name
assert sha256(BASE.read_bytes()).hexdigest() == 'd36d48862bc4e7003d8acc83b8c79f2ddbfdeed3d090526fb4cb64497d511d20'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
with ZipFile(BASE) as f:
    root = ET.fromstring(f.read('word/document.xml'))
p = list(root.iter(W+'p'))


def text(index, *parts):
    runs = list(p[index].iter(W+'t'))
    assert len(parts) == len(runs), index
    for node, value in zip(runs, parts):
        node.text = value


def label(index, heading, body):
    text(index, heading + '  ', body)


def spacing(indices, line, after):
    for i in indices:
        fmt = p[i].find(W+'pPr').find(W+'spacing')
        fmt.set(W+'line', str(line))
        fmt.set(W+'after', str(after))


# I. Both illustrations are retained. The UI replay and the retrieval example
# come from different runs and carry their own dates and source locators.
text(25, 'The system helps readers verify answers against overhead contact system (OCS) standards. In the bolt test (Q003), clause 3.4 specifies slow application of torque and inspection for damage or permanent deformation.')
label(28, 'Fig. 1.', 'Q003. December replay and TB/T 2074-2020, clause 3.4, PDF page 6.')
text(29, 'Q041 asks about instrument accuracy. A search can find the right page but return a tolerance for a different quantity.')
label(31, 'Fig. 2.', 'Q041. First-ranked clauses in TB/T 2074-2020, PDF page 10.')
text(32, 'Clause 5.6.2 specifies accuracy better than ±3%. Text extraction changed “±” to “士”, so even the right clause needed a check against the PDF.')
label(33, 'Research questions.', 'Does combining word and vector search improve recall? Does filtering reduce wrong-edition answers? Can screening limit unsupported answers without excessive refusal?')
spacing([25, 29, 32, 33], 295, 40)

# II. Record execution and review as distinct milestones.
text(35, 'Progress against the proposal')
text(36, 'The retrieval-augmented generation (RAG) system returns answers with page references. Testing is complete for all five configurations. The questions and grades still require human review.')
label(37, 'Table 1.', 'Progress against the proposed milestones as of 30 December 2026.')
for i, row in enumerate([
    ('Milestone', 'Evidence', 'Status'),
    ('W11  Index', '25 standards, 3,341 indexed passages', 'Complete'),
    ('W16  System', 'Cited answers and source navigation', 'Operational'),
    ('W17  Test set', '20 development and 80 test questions', 'Frozen'),
    ('W17  Review', 'Source checks for all 100 questions', 'Pending'),
    ('W20  Trials', '80 questions × 5 configurations', 'Runs complete'),
    ('W20  Scoring', '296 distinct records for human review', 'Provisional'),
]):
    for j, field in enumerate(row):
        text(38 + 3*i + j, field)
text(60, 'Fifteen files yielded 25 standards because one volume contained 11 separately numbered parts. Each passage in SQLite links a BGE-M3 vector to its standard number, edition and source location.')
text(61, 'The Streamlit application resolves follow-ups, checks the edition and ranks passages. The Evidence Gate screens the top five. If none qualifies, the system stops. Otherwise, DeepSeek Flash answers from the retained passages.')
text(62, 'Experimental design and reproducibility')
text(63, 'The development set had 16 answerable and four unanswerable questions. The test set had 64 and 16 respectively. Related questions stayed together. Only development data informed calibration before the 12 November freeze.')
text(64, 'Table 2 uses the original runs. The 400 first attempts include nine citation failures. Nine retries were kept separate. On 29 December the search settings and prompt still matched the archive, although the application code had changed.')
extra = deepcopy(p[64])
extra.find('.//'+W+'t').text = ('All 252 software tests passed in a clean environment on the same computer. '
    'The 744 exploratory attempts in December included repeat runs and conflicting evidence. They are analysed separately.')
p[64].addnext(extra)
text(65, 'Review status and risk of bias')
text(66, 'The same AI assistant drafted the questions and graded the answers. Hiding configuration names during grading cannot remove this shared bias.')
text(67, 'Only identical questions, answers, claims, ordered evidence and response states shared a grade. Of 296 records, 240 covered one attempt each and 56 covered the other 160. All 400 attempts remain in the analysis.')
spacing([36, 60, 61, 63, 64, 66, 67], 300, 70)

# III. Keep errors in the original denominator. Supplementary retrieval trials
# do not enter the primary comparisons.
text(69, 'RQ1. Did Hybrid retrieve more reference passages?')
text(70, 'BM25 scores word matches after Jieba segmentation. Dense compares BGE-M3 vectors by cosine similarity. Hybrid combines the normalised scores. The three candidate weights tied on the development set, so the tie rule gave each method equal weight.')
label(71, 'Table 2.', 'November results for 64 answerable questions. Answer grades are provisional.')
text(73, 'Hit in top five')
text(74, 'Fully correct answer')
label(85, 'Hybrid ranked between BM25 and Dense on Recall@5.', 'Before screening, Hybrid retrieved the reference passage on 12 more questions than Dense and one fewer than BM25. The differences in Recall@5 were +18.75 percentage points (95% interval +6.90 to +32.00) and −1.56 points (−4.35 to 0.00). Paired bootstrap sampling kept related questions together across 2,000 resamples of 50 groups.')
text(86, 'Of the 61 Hybrid hits, 56 yielded fully correct answers. In Q008 a different passage supported the answer, bringing the total to 57. Hybrid exceeded the planned 80% targets for recall and correctness and the 90% target for citation support (140/141 cited claims) in the preliminary assessment.')
text(87, 'RQ2. Did edition filtering prevent wrong-edition answers?')
label(88, 'Neither setting produced a wrong-edition answer (0/68).', 'Of 68 requests, four specified an unavailable edition. Hybrid stopped before searching. With only the family restriction (A1), Flash declined all four. The main collection had one edition per family, so competing editions could not affect this comparison.')
text(89, 'In a separate BM25 search of 2010 and 2020 excerpts from TB/T 2073 and TB/T 2074, filtering raised first-place matches from 13/16 to 16/16. This shows a retrieval benefit on those excerpts. Its effect on generated answers remains unresolved.')
text(90, 'RQ3. Did the Evidence Gate reduce unsupported answers?')
text(91, 'The gate accepts a passage if term coverage reaches 0.20 or raw cosine similarity reaches 0.50. Turning it off (A2) leaves prompts, citation checks and error handling unchanged.')
label(92, 'Screening reduced model calls from 74 to 70.', 'Each setting produced one unsupported answer in 80 attempts, handled 14/16 unanswerable questions correctly and falsely refused none of the 64 answerable questions. In Q050 the answer included the correct limit of at least 600 mm per side (TB/T 2180-2018, clause 4.10.5). It also applied a stricter limit of over 600 mm from another device. All five passages had passed the gate.')
spacing([70, 85, 86, 88, 89, 91, 92], 298, 78)

# IV and V. Week numbers follow the proposal, including the planned break.
text(94, 'Verification and delivery schedule')
label(95, 'Weeks 18–19.', 'I will check each of the 100 questions against its source, recording the edition, page, clause, units and conditions. For unanswerable questions I will check why the system should decline or ask for clarification. I will log corrections separately from the frozen set.')
label(96, 'By Week 20.', 'I will rescore the 296 records using the proposed rubric with configuration names and previous grades hidden. I will retain both grades, explain disagreements and recalculate the results. Having seen the aggregate results, I can provide a retrospective review but cannot claim independent replication.')
label(97, 'Week 21.', 'I will verify the results tables, finish the report and record a demonstration of a citation, a missing edition and a misread symbol before the planned break in Weeks 22–23.')
label(98, 'Week 24.', 'I will test the installation from the documented instructions and check the final report, software, evaluation records, Portfolio and video for submission.')
spacing([95, 96, 97, 98], 308, 90)
text(100, 'Limitations and their implications')
label(101, 'Question coverage.', 'The 64 answerable questions cover five PDFs. All specify a standard and year, 52 directly and 12 through earlier turns. On 12 selected questions in everyday language without identifiers, BM25, Dense and Hybrid found the target 2, 8 and 9 times respectively. These questions also used different standards. The comparison cannot isolate the effect of wording.')
label(102, 'Edition coverage.', 'The older scans lack searchable text. Until two authorised, searchable editions are available for each family, I will restrict the two-edition findings to the verified excerpts.')
label(103, 'Warnings can hide correct answers.', 'In December, a new display check flagged 12 of 64 saved Hybrid replies, including nine provisionally correct answers. In Q041, the answer preserved ±3% despite the extraction error in the cited text. I will check each flagged reply against the PDF before deciding when to warn readers and when to withhold an answer. The system is intended for document study, not operational decisions.')
spacing([101, 102, 103], 305, 90)

OUT.parent.mkdir(exist_ok=True)
with ZipFile(BASE) as source, ZipFile(OUT, 'w') as dest:
    for part in source.infolist():
        data = source.read(part)
        if part.filename == 'word/document.xml':
            data = ET.tostring(root, encoding='UTF-8', xml_declaration=True, standalone=True)
        dest.writestr(part, data)
print(OUT)
