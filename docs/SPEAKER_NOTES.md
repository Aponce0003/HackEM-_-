# Speaker notes (Issue #21)

Draft scripts for the 10-minute presentation on **Tuesday 1 December 2026**, one per slide. The same notes are in the slide deck's presenter view. Each member picks a part and rewrites their lines in their own words; read the key number aloud. Lines in [brackets] are for you to fill in.

Deck: https://claude.ai/artifact/7dUdrhCngi3MPRgj9UqVaK (private until the owner shares it). Plan and timings: `docs/PRESENTATION.md`.

## Part A — slides 1–4 (3:00)

**1. Title and the claim**

PART A (about 0:45). Hi, we’re Team HackEM. The paper we picked, Rajagopal and colleagues, 2020, says a stacking ensemble — random forest, KNN and logistic regression combined by an SVM — reaches 0.94 accuracy on the UNSW-NB15 test set. That’s their Table 4. Our job was to rebuild their method from the paper alone and see what we actually get. Key number: 0.94, the paper’s claim.

**2. The data**

PART A (about 0:45). We picked this paper because the data is public and fixed: UNSW-NB15 has official training and test files, and the paper lists the exact counts in its Table 1. We downloaded the official files and checked them: 175,341 training records, 82,332 test records, and all 10 classes match the paper exactly. So any difference we find is not because we used different data. Key number: 82,332 test records, the same set the paper scored on.

**3. The method**

PART A (about 0:45). Here’s the method. We take the paper’s 11 features, prepare them — fitted on training data only, so nothing leaks from the test set — and train three base models: random forest, KNN and logistic regression, with the settings from the paper’s Table 3. An SVM then learns to combine their predictions. The paper leaves 19 choices out, like how to scale the data, so we wrote each one down instead of guessing silently. Key number: 19 unstated choices, all logged.

**4. Baseline first**

PART A (about 0:45). Before the full model, we scored simple baselines on the same test set. Always guessing “attack” gets 0.55, because 55% of test records are attacks. Random forest alone already gets 0.8675. That’s important: it means the stacking step on top doesn’t add anything on this data. I’ll hand over to [Part B presenter] for the main result. Key number: 0.8675, random forest alone.

## Part B — slides 5–7 (3:15)

**5. Headline result**

PART B (about 1:15). Here’s the headline. The paper reports 0.94 accuracy; built as the paper describes, we get 0.8648 on the same 82,332 test records. Orange is the paper, blue is us. We actually catch more attacks — recall 0.98 against 0.93 — but our precision and false alarm rate are much worse. The false alarm rate is the big one: 27.9% for us against 5.2% in the paper — and the paper’s own counts actually give 4.4%, so even its 5.2% doesn’t add up. Key number: 0.8648.

**6. Confusion counts**

PART B (about 0:45). This shows where the accuracy goes. We miss fewer attacks than the paper — 810 against 2,797 — but we flag 10,322 normal records as attacks, against the paper’s 1,635. That single row is most of the gap. Key number: 10,322 normal records flagged.

**7. What we ruled out**

PART B (about 1:15). Is the gap just bad luck or our choices? We checked. Six different random seeds all land between 0.8647 and 0.8662. Three other ways of preparing the data, which the paper didn’t specify, all give about 0.864 to 0.865. Removing test rows that are copies of training rows gives 0.8603. And when we cross-validate on the training data the way the paper’s Table 5 does, we score 0.9619 — higher than their 0.9285. So on the training data our model isn’t weaker, though that cross-validation number is a little optimistic because the training file has many duplicate rows. Handing over to [Part C presenter]. Key number: a standard deviation of only 0.0006 across seeds.

## Part C — slides 8–10 (2:45)

**8. Where the false alarms are**

PART C (about 1:15). So where do the false alarms come from? 87.4% of them are normal records with one value of a feature called sttl, the time-to-live: 254. In the training file, records with sttl 254 are about 90% attacks. In the test file, normal traffic with 254 doubles, from 20% to 41% of normal records — and most of those get flagged as attacks. We want to be careful: this shows where the errors concentrate, not a proven cause, and the paper used the same files, so we can’t say how they reached 0.94. Key number: 87.4%.

**9. It reproduces**

PART C (about 0:45). Everything you’ve seen comes from one command. It starts from the raw data files, audits them, trains the baseline and the stacking model, builds the comparison table, and checks the result matches our saved run. It finishes in about two and a half minutes and says REPRODUCED. [Play the 30-second clip here.] Key number: 147.6 seconds, start to finish.

**10. Limitations and takeaways**

PART C (about 0:45). To wrap up: we only reproduced the UNSW-NB15 part, and the settings the paper didn’t state are our best proposals. What we found: 0.8648, not 0.94, and we ruled out luck, the preprocessing choices we tried, and a weaker model. [Say your team’s lesson here, in your own words.] Thank you — happy to take questions. Backup slides are after this one.

## Backup slides (questions only)

**Backup: 10-class results**

BACKUP, for questions. If asked about the 10-class results: our accuracy is 0.7533 on the full test set. The easy and hard attack types mostly match the paper’s Table 6. One caveat: the paper’s Table 6 only adds up to 51,535 records, not the full test set, and the paper doesn’t say which ones, so we compare patterns, not exact numbers.

**Backup: data quality and leakage**

BACKUP, for questions. If asked about data quality: no missing values; lots of duplicate rows, which we kept because the paper’s counts include them, and scoring without the copied test rows barely changes the result. If asked about leakage: an automated check runs the real training code on a 5,000-row sample and confirms no test-only row is used for fitting; it catches a deliberate leak, so the check works. Its limit: test rows identical to a training row can’t be told apart.
