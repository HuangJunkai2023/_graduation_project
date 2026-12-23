# Midterm defence · English script

## 01　0:00–0:13　Midterm defence

Hello, I’m Junkai Huang. My project now answers questions about overhead contact system standards and shows the supporting passages.

## 02　0:13–0:19　Contents

I’ll show the system, the tests and what remains to check.

## 03　0:19–0:22　Completed work

Here is a working example.

## 04　0:22–0:48　A working question-answering system

In this saved response, a reader asks how to perform a tightening torque test. The system finds five passages in the requested edition. DeepSeek explains how to apply torque and check for damage. The citation opens page six for direct inspection.

## 05　0:48–1:19　From documents to cited answers

The index contains twenty five documents and over three thousand passages. Each passage keeps its original location. The system checks the standard number and year, then ranks the passages. The Evidence Gate screens the top five before generation. A separate check compares the model’s quotations and numerical values with the text.

## 06　1:19–1:23　System verification

What happens when a check fails?

## 07　1:23–2:01　Why the system withheld an answer

Here the reader asks about instrument accuracy. Page ten also gives a torque tolerance for the assembly. In the original experiment, Dense picked that tolerance, while Hybrid found the instrument requirement. A later check exposed a different problem. Text extraction turned the plus or minus sign into a Chinese character. Unable to verify the value, the system withheld the answer and offered the original page.

## 08　2:01–2:05　Experimental results

How often did retrieval succeed?

## 09　2:05–2:40　Benchmark and controlled experiments

Twenty questions guided parameter selection. Eighty separate questions tested five configurations. Three compared retrieval methods. Two switched off either the year check or the gate. All four hundred first attempts count, including nine citation failures. The same assistant prepared questions and scored outputs with configuration names hidden. Independent review is still pending.

## 10　2:40–3:17　BM25 found the most target passages

For the sixty four answerable questions, a hit means the target passage appeared in the top five. Keyword search found sixty two targets, Dense found forty nine, and Hybrid found sixty one. Hybrid beat Dense but fell one short of keyword search. Every question already identified a standard and edition. Hybrid gave fifty seven fully correct answers, so finding the passage alone was not enough.

## 11　3:17–3:50　What changed when checks were disabled?

Both settings had zero wrong editions, but each family had only one edition available. In a separate test with two editions, filtering raised first place matches from thirteen to sixteen out of sixteen. That tested retrieval only. The gate removed twenty two passages and saved four model calls. Both settings still mixed up two devices in the same answer.

## 12　3:50–3:54　Progress and next steps

One change is already visible.

## 13　3:54–4:28　What works and what remains to verify?

After discussing two standards, the reader mentions “that standard”. The earlier system chose one. The revised interface asks the reader to choose, then resumes the question. The software passed a hundred and forty five tests. My next priorities are independent checks of twenty selected cases and testing complete answers across editions where the source material allows.

## 14　4:28–4:35　Questions

Readers can now check the evidence behind each answer. Thank you.
