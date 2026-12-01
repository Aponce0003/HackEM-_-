# Presentation outline (Issue #21)

**Thursday 3 December 2026 · 10-minute limit.** (Moved from Tuesday 1 December; date change reported by joromanii on 2026-12-01.) Each member presents one part and states the **one number** they explain (readiness checklist item 15). Presenter names are filled in by the members themselves.

## 10-minute version (redesigned 2026-12-01; first version approved by Aponce0003 in PR #28; the team can still adjust)

**Slide deck:** https://claude.ai/artifact/7dUdrhCngi3MPRgj9UqVaK: 10 slides plus 3 backup slides, dark theme, told as a short detective story (claim → rebuild → plot twist → suspects cleared → clue → live demo → verdict). It's private until the repo owner shares it from the deck's Share menu, and it exports to PowerPoint or PDF for the offline copy. **Speaker notes:** [`docs/SPEAKER_NOTES.md`](SPEAKER_NOTES.md).

10 slides, **8:30 of talking** plus 1:30 of buffer for slide changes, the switch to the demo and hand-offs. Three parts, one per member. Every number is from `docs/REPORT.md` and its results files; nothing new is claimed.

| # | Slide | Say this (one line) | Key number | Source | Time | Part |
|---|---|---|---|---|---:|---|
| 1 | Hook: the claim | "A paper says its AI spots attacks with 94% accuracy. We rebuilt it." | 0.94 (`paper-reported`, Table 4) | `docs/PAPER_METHOD.md` | 0:40 | A |
| 2 | The test data | Same official files as the paper; all 10 class counts match Table 1 | 82,332 test rows | `results/unsw_audit/2026-11-15_audit/` | 0:40 | A |
| 3 | Three detectives and a judge | RF, KNN, LR vote; an SVM judge combines them (stacking). 19 choices we had to make, logged as D1–D19 | 19 | `scripts/models.py`, `docs/DEVIATIONS.md` | 0:50 | A |
| 4 | Warm-up: simple models | Always "attack" 0.5506; random forest alone 0.8675, about the same accuracy as the full ensemble (0.8648) | 0.8675 | `results/runs/2026-11-15_baseline_binary_seed42/` | 0:35 | A |
| 5 | The plot twist | 0.8648 vs 0.94; we catch more attacks (98.2% vs 93%) but false alarms are 27.9% vs 5.2% | 0.8648 | `results/comparison/2026-11-15_table4/` | 0:50 | B |
| 6 | Where the points go | 10,322 normal records flagged vs the paper's 1,635 | 10,322 | fig2, `counts.csv` | 0:40 | B |
| 7 | Suspects cleared | Not luck (seeds 0.8647–0.8662), not our setup (variants 0.864–0.865), not copied rows (0.8603), not a weaker model (CV 0.9619 vs 0.9285, ours optimistic) | range 0.0016 across six seeds (`measured`, seed_spread.csv) | fig5, `summary_vs_table5.csv` | 1:00 | B |
| 8 | The clue: sttl = 254 | 90% attacks in training (`derived`); share of normal traffic at 254 doubles 20% → 41% in testing; 87.4% of false alarms are there. Not a proven cause | 87.4% | `fp_by_sttl.csv`, `sttl_by_split_label.csv` | 1:00 | C |
| 9 | LIVE demo | The saved model (0.8648, checked) judges test records live; press T to show normal traffic at sttl 254 being flagged (about 60% are, `measured`: 9,025 of 15,049 in fp_by_sttl.csv); the scoreboard counts random records only | 0.8648 | `scripts/live_demo.py`, `results/runs/2026-12-01_live_model_seed42/` | 1:30 | C |
| 10 | The verdict | Found / can't say / learned; questions | — | `docs/REPORT.md` §7 | 0:45 | C |
| | | | | | **8:30** | |

**Part times:** A (slides 1–4) 2:45 · B (slides 5–7) 2:30 · C (slides 8–10) 3:15.

**Live demo:** start it before the talk (`.venv/bin/python scripts/live_demo.py`, then open http://127.0.0.1:8000 in a browser tab). It runs offline on the presenting laptop, which needs the repo, `.venv`, the UNSW-NB15 files and the saved model from `scripts/train_and_save.py`. If it fails, say "the same model is in our saved results" and move on; the recorded clip (#22) is the fallback.

**Backup slides (questions only):** one-command reproduction (`reproduce.py`, 147.6 s), 10-class recall (fig6), data quality and the leakage check.

**Rules of thumb for the dry run:** one idea per slide; read the key number aloud; if a part runs long, cut words, not slides 5–8 (readiness item 13 says the results section must stay intact); rehearse the demo switch at least once.

## Full outline (backup and Q&A)

The original 16-slide plan, kept so any slide can be pulled back in.

| # | Slide | Content | Key number | Source | Presenter |
|---|---|---|---|---|---|
| 1 | Title | Team, course (CIS 3370), paper title | — | — | |
| 2 | The claim | One sentence: stacking (RF, KNN, LR → SVM), 11 features, UNSW-NB15 test set, accuracy 0.94 | 0.94 (`paper-reported`, Table 4) | `docs/PAPER_METHOD.md` | |
| 3 | Why this paper | Public data, standard models, exact counts we could check; switched from the CIC-IDS2017 paper on 2026-11-13 | — | `docs/USER_STORIES.md` M1-7 | |
| 4 | The data | Official training/testing files; counts match Table 1 exactly; 68% attacks in training, 55% in testing | 175,341 / 82,332 rows | `results/unsw_audit/2026-11-15_audit/` | |
| 5 | Data quality | No missing values; many duplicates (67,601 in training); `service` "-" in about half the rows | 67,601 | `duplicates.csv`, `values_service.csv` | |
| 6 | Method | Pipeline diagram: 11 features → transform/scale/one-hot → RF, KNN, LR → 10-fold stacking → SVM | 10 folds | `scripts/models.py` | |
| 7 | Choices the paper left out | Proposed D-items, highlight D4 (transform), D14 (positive class), D15 (FAR) | 19 proposed choices | `docs/DEVIATIONS.md` | |
| 8 | Baseline | Majority class 0.5506; RF alone 0.8675 | 0.8675 | `results/runs/2026-11-15_baseline_binary_seed42/` | |
| 9 | Headline result | Paper / ours / difference table | 0.8648 vs 0.94 | `results/comparison/2026-11-15_table4/comparison.md` | |
| 10 | Confusion counts | We catch more attacks (FN 810 vs 2,797) but flag far more normal traffic (FP 10,322 vs 1,635) | FAR 27.9% vs 5.2% | `counts.csv` | |
| 11 | Is it random? Is it our preprocessing? | Seeds 0.8647–0.8662; three preprocessing variants 0.864–0.865 | SD 0.0006 | `seed_spread.csv`, `variants.csv` | |
| 12 | Is our model weaker? | 10-fold CV on training: ours 0.9619 vs paper 0.9285 (ours optimistic: duplicate rows) | 0.9619 | `results/runs/2026-11-15_cv_train_stacking_seed42/` | |
| 13 | Where the false alarms are: `sttl` shift | `sttl` = 254 is about 90% attacks in training (`derived`); its share of normal traffic doubles in testing (20% → 41%); 87% of false alarms are there. A concentration, not a tested cause | 87.4% | `fp_by_sttl.csv`, `sttl_by_split_label.csv` | |
| 14 | Multiclass | Same easy/hard classes as the paper's Table 6; 0.7533 accuracy | 0.7533 | `results/runs/2026-11-15_stacking_multiclass_seed42/` | |
| 15 | Limitations | UNSW-NB15 only; unstated settings are ours; paper's 0.94 (0.946 `derived` from its counts) not explained | — | `docs/REPORT.md` §7 | |
| 16 | Takeaways | What we learned about reproducing IDS papers | — | — | |

**Figures for the full outline:** [`results/figures/2026-11-19_figures/`](../results/figures/2026-11-19_figures/figures.md): slide 9 → fig1, slide 10 → fig2, slide 11 → fig5, slide 13 → fig3 and fig4, slide 14 → fig6.


## Dry run log (Issue #21)

Record every run-through. Readiness item 13 needs at least one inside 10:00 with the results section (slides 5–8) intact. Include the live demo in at least one timed run.

| Date | Duration | Within limit? | Results section intact? | Notes |
|---|---|---|---|---|
| | | | | |
