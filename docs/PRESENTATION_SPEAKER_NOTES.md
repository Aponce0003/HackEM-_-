# Presentation speaker notes (Issue #21)

**Presentation:** Thursday 3 December 2026 · **Limit:** 10 minutes  
**Plan:** 9 minutes speaking + 1 minute for hand-offs and slide changes.  
**Important:** The three parts below are placeholders. The team should choose who presents each part and replace A/B/C with names. Do not claim a dry run has happened until the team records its actual time in `PRESENTATION.md`.

These notes follow the 10-slide outline in [PRESENTATION.md](PRESENTATION.md). Keep the result section intact if time is short.

## Part A — Slides 1–4 (about 3:00)

### Slide 1 — Title and claim
“Our project checks whether we can reproduce a result from a published network intrusion detection paper. Rajagopal and the other authors reported 0.94 accuracy using a stacking ensemble on UNSW-NB15. We rebuilt the method and compared our results with theirs.”

### Slide 2 — Paper and data
“We used the official UNSW-NB15 training and testing files. The training file has 175,341 records, and the test file has 82,332. We checked the class counts, and they match the counts reported in the paper. This gives us a consistent dataset to compare against.”

### Slide 3 — Method
“The model uses 11 features. We preprocess the data, then train three base models: random forest, K-nearest neighbors, and logistic regression. Their predictions are combined by an SVM meta-model. The paper does not explain every implementation detail, so we documented 19 choices that we had to make.”

### Slide 4 — Baseline
“Before evaluating the full stacking model, we tested simpler baselines. Random forest by itself reached 0.8675 accuracy. That matters because it gives us a reference point: the stacking model should be compared not only with the paper, but also with a simpler model.”

## Part B — Slides 5–7 (about 3:15)

### Slide 5 — Main result
“The main result is that we did not reproduce the paper’s reported accuracy. The paper reports 0.94, while our stacking model reached 0.8648. That is a difference of 0.0752, or about 7.5 percentage points. We report this honestly rather than changing the method just to make the number look closer.”

### Slide 6 — Confusion counts
“Our model caught 44,522 attacks and missed 810. But it also incorrectly flagged 10,322 normal records. The paper reports 1,635 false positives. So our model has high attack recall, but it creates many more false alarms for normal traffic.”

### Slide 7 — Checks on the gap
“We tested whether the difference was caused by random variation, preprocessing, or duplicate records. The six seed runs stayed between 0.8647 and 0.8662. The preprocessing variants were also close to the original result. Removing test rows duplicated from training did not close the gap. These checks rule out those tested explanations, but they do not tell us exactly how the paper obtained 0.94.”

## Part C — Slides 8–10 (about 2:45)

### Slide 8 — False-alarm pattern
“We looked more closely at the false positives. About 87.4 percent of them were normal test records with an `sttl` value of 254. That value is much more associated with attacks in the training data. This is where our false alarms are concentrated, but we did not prove that this feature shift caused the overall difference.”

### Slide 9 — Reproducibility
“We also created a one-command reproduction process. It runs the audit, baseline, stacking model, and comparison. The saved rerun produced the same headline metrics as the earlier run, and the complete run took about 147.6 seconds. We have a short recorded clip planned for the presentation because a live run would take too much of our time.”

### Slide 10 — Limitations and takeaway
“Our work only evaluates the UNSW-NB15 part of the paper. Some implementation settings were not specified by the authors, so we had to make and document our own choices. We cannot determine exactly how the paper reached its reported result. Our main takeaway is that reproducing a research result means documenting the method, checking the data, and reporting differences honestly.”

## Quick Q&A reminders

- **Did you reproduce 0.94?** No. Our measured accuracy is 0.8648.
- **Is the project a failure?** No. The goal was to test reproducibility and explain what the evidence supports.
- **Why is false alarm rate higher?** Our measured FAR is 27.90% using FP/(FP+TN). The paper reports 5.2%, but its own confusion counts imply about 4.42% under that formula.
- **Did you prove `sttl` caused the gap?** No. We found a concentration of false alarms, not a tested cause.
- **Why not run the demo live?** The full pipeline takes about 2.5 minutes, so a short recording is safer within a 10-minute presentation.

## Before presenting

- [ ] Assign A, B, and C to actual team members.
- [ ] Each member confirms their section and the key number they will explain.
- [ ] Run the full presentation at least once and record the actual duration in `PRESENTATION.md`.
- [ ] Keep the results slides intact during timing adjustments.
- [ ] Record the demo and test that it plays from the presentation computer with the network turned off.
