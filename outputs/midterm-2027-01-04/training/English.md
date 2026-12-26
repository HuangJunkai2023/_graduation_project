# Midterm defence · English script

## 01　0:00–0:13　Cover

Good morning. I’m Junkai Huang. I’ll show how my system answers questions about overhead contact system standards and how I tested it.

## 02　0:13–0:46　Project Progress

I indexed twenty-five standards from fifteen files. Each of the 3,341 passages has a vector for semantic search. The benchmark contains a hundred questions. I completed four hundred test runs across five configurations. In December, the system passed 249 software tests and twenty-one browser checks. Manual verification is the next step.

## 03　0:46–1:20　System Implementation

Here, a reader asks how to apply torque and what to inspect. The system checks the edition, then combines keyword and semantic search. If no passage passes the Evidence Gate, it stops. Otherwise, DeepSeek drafts an answer. In this saved example, the reader can open page six and check the test procedure against the original standard.

## 04　1:20–2:01　Experimental Design

Related questions stayed in the same set. Twenty questions guided parameter selection. I tested five configurations on the remaining eighty using DeepSeek Flash. Three compare retrieval methods. Two disable either the year check or the gate. All first attempts count, including nine citation failures. The same AI assistant drafted questions and assigned preliminary grades with configuration names hidden. That still leaves a risk of bias.

## 05　2:01–2:48　Retrieval Performance

For each answerable question, I checked whether the reference passage appeared in the top five. BM25 found it in sixty-two cases, Hybrid in sixty-one and Dense in forty-nine. Exact technical terms may help explain why BM25 performed well here. Why did Dense miss question forty-one? It found a tolerance in newton metres. The question asked about instrument accuracy, measured as a percentage. Hybrid found that requirement on the very same page. Here, the unit helps us spot the difference.

## 06　2:48–3:23　Standard Edition Verification

Clause three point eight describes transmission efficiency in one edition and dropper fatigue in another. Neither configuration gave a wrong-edition answer in the main test. But each family had only one edition available. I then tested paired excerpts from two editions. Filtering improved first-place matches from thirteen to sixteen out of sixteen. This measures clause selection only.

## 07　3:23–4:03　Evidence Verification and Error Analysis

For unanswerable questions, the gate removed twenty-two of fifty passages and saved four model calls. Each setting still produced one unsupported answer. In question fifty, all five passages passed, but the answer applied a requirement to the wrong device. A separate check caught another problem. Text extraction changed a plus-or-minus sign into a Chinese character. The system withheld the answer and directed the reader to the original page.

## 08　4:03–4:35　Conclusions and Next Steps

BM25 had the highest recall here. Filtering helped locate clauses, and the gate saved calls. I plan to verify all hundred questions against the sources and manually rescore 296 distinct records. I’ll report where my judgements differ from the initial grades. Thank you. I welcome your questions.
