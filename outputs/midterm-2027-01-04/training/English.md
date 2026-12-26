# Midterm defence

Slides 1–8 form the five-minute talk. Use slides 9–13 only for questions.

## 01　0:00–0:16　Midterm presentation

Good morning. I’m Junkai Huang. My system answers questions about railway overhead line standards.

If it cites the right page, can we trust the answer?

## 02　0:16–0:44　A working system for 25 standards

I indexed twenty-five standards. How should I tighten a bolt during a torque test?

My system sends relevant passages from the requested edition to DeepSeek.

The green answer says to apply torque slowly and check for damage. Click the citation, and both instructions appear on page six.

## 03　0:44–1:31　When a symbol needs a second look

How accurate must the tester be? The PDF says “better than plus or minus three percent”. In November, Flash got it right.

But look at the sign. During text extraction, it became a Chinese character. My new check compared the saved answer with that faulty text. The symbols didn’t match, so it blocked a correct answer.

In a separate December replay, the warning tells readers to check the PDF. Of twelve replies blocked overall, nine had initially been marked correct.

## 04　1:31–2:09　Five ways to answer the same 80 questions

What does Flash see before it answers? Each row uses the same eighty questions.

B1 matches words. B2 matches meaning. B3, in blue, combines both. It checks the requested year and screens passages for relevance.

A1 allows any year of the same standard. A2 skips screening but keeps the year check.

The same AI wrote the questions and graded the answers, so scores are provisional.

## 05　2:09–2:48　RQ1    Which search found the right passage?

Back to the tester. I split Chinese into words with Jieba. BM25 favours rare matches like “accuracy”.

BGE-M3 turns questions and passages into vectors. Dense compares their directions using cosine similarity. It picked torque tolerance.

Hybrid averaged both scaled scores and put accuracy first.

BM25 led by one hit on the main test. Hybrid led on twelve everyday questions from other standards.

## 06　2:48–3:28　RQ2    Did filtering prevent wrong-edition answers?

Next, why were there no wrong-edition answers? Only one edition per standard was searchable. The filter stopped four requests for missing editions. Without it, Flash declined all four anyway.

I then tested excerpts from two editions. Here, one clause number refers to different tests. Filtering put the requested fatigue test first.

This shows better retrieval. Its effect on answers remains unclear.

## 07　3:28–4:04　RQ3    Did screening reduce unsupported answers?

Finally, the Evidence Gate skips generation if no passage looks relevant. It saved four calls on questions like tomorrow’s weather.

Yet both settings made the same mistake. The reader asked about the device in green. Exactly six hundred millimetres is enough.

The answer added the red rule requiring more than six hundred. It looked relevant, but it covered another device on the same page.

## 08　4:04–4:35　What the tests show and what remains

So the right page alone isn’t enough. We still need to check each symbol and ask which device the rule covers.

By week twenty, I plan to check all one hundred questions against the originals.

Identical results on the same question share a grade, leaving two hundred and ninety-six records to rescore. I’ll report any changes. Thank you.

## 09　Q&A　How the current system works

**How does the system get from a question to the source?**

Take the bolt question. Before anyone asks it, I’ve already split the standards into passages and saved the edition and page for each one.

When the question comes in, my system checks the edition, ranks the passages and screens the top five.

DeepSeek writes from the passages that pass. My program then checks the citations. The newer version also checks quantities. The reader can open the page and verify the wording.

The system passed 249 automated tests and 21 browser checks.

## 10　Q&A　How Hybrid combines the two scores

**Why did the top passage change, how did you choose the weight, and does wording matter?**

For the tester question, I scaled the keyword and cosine scores separately from zero to one. At equal weights, the accuracy passage scored point eight seven three. Torque tolerance scored point eight five nine. That put accuracy first.

All three weights tied on the development set, so I used the preset tie-break rule.

Compare the last two rows. For the same twelve facts without identifiers, everyday wording cut keyword hits from ten to two. Hybrid went from ten to nine.

## 11　Q&A　What the Evidence Gate can filter

**What does the gate remove, and why did it miss the device error?**

The gate asks whether a passage is worth sending to the model.

It passes if term coverage reaches twenty percent or if the raw cosine similarity reaches zero point five. BM25 only supplies the first signal.

To isolate the gate, I kept the saved rankings fixed and applied the rule again. It kept twenty-eight of fifty passages on unanswerable questions.

On the device question, all five passed. They looked relevant, but relevance alone couldn’t tell us which rule applied.

## 12　Q&A　First attempts and provisional scores

**Why are there 296 grades for 400 first attempts?**

All four hundred first attempts count. If two runs of the same question produced the same answer, claims and status, I also checked that the evidence matched in content and order. Only then could they share a grade.

Two hundred and forty grades each cover one attempt. Another fifty-six cover the remaining one hundred and sixty.

That’s why I have two hundred and ninety-six records to review. I’ll keep the original scores and report any disagreements.

## 13　Q&A　Flash and Pro on the same inputs

**Why do the examples show Pro? Was it more accurate than Flash?**

The main experiment used Flash. To see what changed with a different model, I later gave Flash and Pro the same seventy inputs each.

For the sixty-four answerable questions, Pro matched the target quotation in six more cases. The median time was about one and a quarter seconds for Flash and two seconds for Pro.

A model can quote the right page and still apply the wrong rule, as we saw with the two devices. I can’t conclude that Pro was more accurate.
