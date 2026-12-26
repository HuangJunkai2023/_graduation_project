# Midterm defence · English script

## 01　0:00–0:12　Midterm presentation

Good morning. I’m Junkai Huang. I’ll show how my system answers two questions about the same railway test.

## 02　0:12–0:45　A working system for 25 standards

I indexed twenty-five standards from fifteen files. My system checks the edition and sends relevant passages to DeepSeek. Here the reader asks how to tighten a bolt. The answer says to apply torque slowly and check for damage or deformation. Clicking the citation opens clause three point four on page six.

## 03　0:45–1:23　When a symbol needs a second look

What about the torque tester? The standard requires accuracy better than plus or minus three percent. Search found the clause, but extraction turned the sign into a Chinese character. In December, the interface asked the reader to check the PDF. I also ran the new check on November’s saved Flash answer. It flagged that answer too, even though it was correct.

## 04　1:23–2:07　How I tested five configurations

I chose settings on twenty questions, then ran the same eighty test questions five ways with DeepSeek Flash. BM25 matches keywords. Dense searches by meaning. Hybrid combines both. I turned off the edition check or the Evidence Gate, one at a time. All four hundred first attempts count. The same AI assistant drafted questions and scored answers with configuration names hidden. Those scores are provisional.

## 05　2:07–2:47　RQ1    Which search found the right passage?

First, did Hybrid find more evidence? I counted a hit if the reference passage appeared in the top five. The system knew the standard and edition for all sixty-four answerable questions. BM25 beat Hybrid by one hit. I then selected twelve facts from four other standards. With everyday wording and no number or year, Hybrid found nine and BM25 found two. The two sets cover different standards.

## 06　2:47–3:22　RQ2    Did filtering prevent wrong-edition answers?

Second, did edition filtering help? Neither setting produced a wrong-edition answer. Only one edition per family was searchable. The filter stopped four requests for missing editions before search. Without it, the model declined all four. In a separate test on excerpts from two editions, filtering moved the requested fatigue test to first place.

## 07　3:22–4:00　RQ3    Did screening reduce unsupported answers?

Third, did the Evidence Gate prevent unsupported answers? It stops generation if no passage looks relevant. It saved four calls on questions outside the standards, including tomorrow’s weather. Both settings still made the same mistake. The answer gave the right limit for one device, then added a rule for another. At exactly six hundred millimetres, only the first condition is met.

## 08　4:00–4:35　What the tests show and what remains

I can now trace an answer back to its source. I still need to check whether the source supports every claim. Identical outputs for the same question can share a grade. By week twenty, I aim to verify all one hundred questions and rescore all two hundred and ninety-six records. I’ll report any changes. Thank you.
