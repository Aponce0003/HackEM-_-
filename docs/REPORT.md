# IDS Capstone Report: reproducing a stacking ensemble on UNSW-NB15

> **Draft, reviewed 2026-11-30.** All measured numbers come from saved, re-runnable runs under `results/`. Method choices marked *proposed* still need team approval (`docs/DEVIATIONS.md`, Issue #5); changing one is a config edit and a re-run. Sections are to be split among members and rewritten in their own words before submission.

Number labels: `paper-reported` · `derived` (arithmetic on paper numbers) · `measured (results/...)` · `unverified`.

## 1. Overview and research question

**Claim:** Rajagopal et al. (2020) report that a stacking ensemble (random forest, K-nearest neighbours and logistic regression, combined by a support vector machine) using 11 UNSW-NB15 features reaches 0.94 accuracy (precision 0.96, recall 0.93, F1 0.95, AUC 0.99, false alarm rate 5.2%) when classifying normal vs attack traffic on the 82,332-record UNSW-NB15 test set (Table 4, `paper-reported`).

**Research question:** Can that Table 4 result be reproduced, and what explains any gap?

**Answer in one paragraph:** No. Built as the paper describes, our stacking ensemble reaches **0.8648 accuracy** on the same test set, with a false alarm rate of **27.9%** instead of 5.2% (`measured (results/comparison/2026-11-15_table4/comparison.csv)`). The gap is not random (six seeds span 0.8647–0.8662) and not explained by the three alternative preprocessing choices we tested (0.864–0.865). On the training file, the same model is not weaker than the paper reports (10-fold CV accuracy 0.9619 against the paper's 0.9285; ours is optimistic because the training file has many duplicate rows). Our false alarms concentrate in one place: 87.4% are normal test records with `sttl` = 254, a value that is about 90% attack traffic in training (`derived`) while its share of normal traffic rises from 20% in training to 41% in testing. The paper used the same files, so this shift doesn't by itself explain the difference between the paper and us; how the paper reached its test result is not determined.

## 2. Paper selection and feasibility

| Field | Decision / evidence |
|---|---|
| Paper | Rajagopal, Kundapur & Hareesha, “A Stacking Ensemble for Network Intrusion Detection Using Heterogeneous Datasets” |
| Venue and year | *Security and Communication Networks*, 2020, article 4586875 |
| DOI | [10.1155/2020/4586875](https://doi.org/10.1155/2020/4586875) |
| Exact claim | Table 4: binary (normal vs attack) stacking ensemble on the UNSW-NB15 test set |
| Paper-reported values | Accuracy 0.94; precision 0.96; recall 0.93; F1 0.95; AUC 0.99; FAR 5.2% |
| Why this paper | Public data, standard scikit-learn-style models, exact confusion counts we can check, and a laptop-sized dataset; feasible in about three weeks (stories M1-7, M1-8) |
| Previous target | Kurniabudi et al. 2020 (CIC-IDS2017, Table 9), dropped 2026-11-13; reason to be recorded by the team in Issue #1 |
| Team meeting | Thursday 2026-11-12, going over the paper (reported by the repo owner; notes in `docs/MEETINGS.md`) |
| Scope | UNSW-NB15 only; the paper's UGR'16 results are not reproduced (D19, proposed) |

**Checks on the paper's own numbers** (`derived`, `docs/PAPER_METHOD.md`): Table 4's counts sum to the test set and imply attack = positive, although §4 says normal is positive. Accuracy and recall look truncated (counts give 0.9462 and 0.9383). FAR 5.2% matches no standard formula (FP/(FP+TN) = 4.42%).

## 3. Dataset

**Source:** official UNSW-NB15 page, https://research.unsw.edu.au/projects/unsw-nb15-dataset → SharePoint folder → *CSV Files / Training and Testing Sets*. Downloaded 2026-11-15. Free for academic research; the five papers listed on that page must be cited.

**Files** (`measured (results/unsw_audit/2026-11-15_audit/files.csv)`):

| File | Rows | Columns | SHA-256 (first 12) |
|---|---:|---:|---|
| `UNSW_NB15_training-set.csv` | 175,341 | 45 | `bec7dd5ec88d` |
| `UNSW_NB15_testing-set.csv` | 82,332 | 45 | `734fe6642edf` |

**Class counts match the paper's Table 1 exactly** in all 10 classes of both files (`measured (results/unsw_audit/2026-11-15_audit/class_counts_vs_table1.csv)`).

**Class balance** (`measured (results/unsw_audit/2026-11-15_audit/binary_balance.csv)`):

| Split | Normal | Attack | Attack share |
|---|---:|---:|---:|
| Training | 56,000 | 119,341 | 68.1% |
| Testing | 37,000 | 45,332 | 55.1% |

Attack classes, rarest first, in training: Worms 130, Shellcode 1,133, Backdoor 1,746, Analysis 2,000 … Generic 40,000 (`class_counts_vs_table1.csv`).

**Data quality** (`measured (results/unsw_audit/2026-11-15_audit/)`):
- No missing or infinite values in any column (`missing_values.csv`).
- `service` is "-" (no identified service) in 94,168 training and 47,153 test rows; treated as its own category (D7).
- Duplicates: 67,601 extra copies of identical rows in training, 26,387 in testing, and 4,247 test rows identical to a training row (`duplicates.csv`). Kept, as the paper's counts include them (D6).

> **TODO (team):** answer the course's "first four questions" for describing data here (readiness checklist item 4), citing the files above.

## 4. Method

The implementation is in scripts/models.py, with run settings in configs/run.toml.

The reproduction uses the paper's 11 selected features: sbytes, sttl, sload, tcprtt, smean, ct_srv_src, ct_state_ttl, ct_src_dport_ltm, ct_dst_src_ltm, ct_srv_dst, and service (D2). Preprocessing is fitted on training data only. The 10 numeric features receive a Yeo-Johnson power transformation and standard scaling (D4, D5). The categorical service feature is one-hot encoded (D3).

The stacking model has three base learners and one meta-learner:

- **Random forest:** 100 trees using the gini criterion.
- **K-nearest neighbours:** 5 neighbours using the Minkowski distance.
- **Logistic regression:** L2 regularization.
- **Support vector machine:** RBF kernel with C = 1.0; it combines the base learners' class-probability outputs generated through 10-fold stratified cross-validation (D10).

The stack is fitted on all 175,341 training records and evaluated once on all 82,332 test records. Attack is treated as the positive class (D14). The false alarm rate is calculated as FP/(FP+TN) (D15), and AUC is calculated from the SVM decision function (D17).

**Reproducibility:** the final-code rerun produced the same headline metrics as the original run. It also records checksums for the scripts (results/runs/2026-11-15_stacking_binary_seed42_rerun_current_code/metrics.csv).

**Environment:** Python 3.11.18, scikit-learn 1.6.1, pandas 2.2.3, and numpy 2.0.2, as pinned in requirements-lock.txt. The recorded run used macOS on Apple silicon, 10 CPUs, and random seed 42 (D13). Runtime was 130 seconds (results/runs/2026-11-15_stacking_binary_seed42/run_meta.json).

## 5. Deviations from the paper

The paper leaves several implementation details unclear. To make the experiment reproducible, the team selected explicit settings and documented them in docs/DEVIATIONS.md. These decisions are **proposed and still require team approval**; they should not be presented as confirmed details of the original paper.

| Unclear or reported paper detail | Choice used in this reproduction | Decision |
|---|---|---|
| Feature selection described as “IG and hashing” | Use the 11 features listed in the paper | D2 |
| Encoding for service not specified | One-hot encoding | D3 |
| Transformation described as “making the distribution normal” | Yeo-Johnson transformation; no missing values required imputation | D4 |
| Scaling method not specified | Standard scaling | D5 |
| Duplicate-row handling not described | Retain duplicates and separately evaluate test records not duplicated in training | D6 |
| Several estimator settings not specified | scikit-learn 1.6.1 defaults; logistic regression max_iter = 1000 | D9 |
| Stacking details beyond Algorithm 1 not specified | 10-fold stratified cross-validation, probability outputs, and no passthrough | D10 |
| Positive class is inconsistent in the paper | Treat attack as positive | D14 |
| False-alarm formula not clearly defined | Use FP/(FP+TN) | D15 |
| Paper evaluates two datasets | Reproduce the UNSW-NB15 experiment only; UGR'16 is out of scope | D19 |

## 6. Results

The results below come from the saved experiment outputs. Supporting figures and their underlying data are documented in results/figures/2026-11-19_figures/figures.md.

### Baseline models

We first evaluated each model separately using the same train/test files, features, and preprocessing as the stacking experiment (results/runs/2026-11-15_baseline_binary_seed42/metrics.csv).

| Model | Accuracy | Precision | Recall | F1 | AUC | FAR |
|---|---:|---:|---:|---:|---:|---:|
| Majority class (always “attack”) | 0.5506 | 0.5506 | 1.0000 | 0.7102 | 0.5000 | 1.0000 |
| Random forest | 0.8675 | 0.8154 | 0.9815 | 0.8908 | 0.9676 | 0.2723 |
| KNN | 0.8667 | 0.8220 | 0.9673 | 0.8888 | 0.9342 | 0.2566 |
| Logistic regression | 0.7720 | 0.7258 | 0.9418 | 0.8198 | 0.8695 | 0.4359 |

### Binary stacking result compared with Table 4

The paper's values below are reported in Table 4. Our values come from results/comparison/2026-11-15_table4/comparison.csv. Attack is positive (D14), FAR is FP/(FP+TN) (D15), and AUC is based on the SVM decision function (D17). Our values are shown to four decimal places; the paper's reported values appear to be truncated (D16).

| Metric | Paper | Our result | Difference |
|---|---:|---:|---:|
| Accuracy | 0.94 | 0.8648 | −0.0752 |
| Precision | 0.96 | 0.8118 | −0.1482 |
| Recall | 0.93 | 0.9821 | +0.0521 |
| F1 | 0.95 | 0.8889 | −0.0611 |
| AUC | 0.99 | 0.9248 | −0.0652 |
| FAR | 5.2% | 27.90% | +22.70 percentage points |

The confusion counts show why the false-alarm rate is higher (results/comparison/2026-11-15_table4/counts.csv):

| Outcome | Paper | Our result |
|---|---:|---:|
| True positives (attacks correctly flagged) | 42,535 | 44,522 |
| True negatives (normal records correctly passed) | 35,365 | 26,678 |
| False negatives (attacks missed) | 2,797 | 810 |
| False positives (normal records incorrectly flagged) | 1,635 | 10,322 |

Our model identifies more attacks than the paper's reported model, but it also incorrectly flags substantially more normal records. As a result, the reported Table 4 performance was **not reproduced**.

### Multiclass results

The secondary 10-class stacking experiment achieved 0.7533 accuracy and 0.4699 macro F1 on the full test set (results/runs/2026-11-15_stacking_multiclass_seed42/metrics.csv). The random-forest baseline achieved 0.7547 accuracy (results/runs/2026-11-15_baseline_multiclass_seed42/metrics.csv).

The paper's Table 6 uses a 51,535-record subset whose selection is not explained (N4). Because of that difference, we compare per-class recall rather than treating the overall scores as directly comparable.

| Class | Paper recall (Table 6) | Our recall | Test rows |
|---|---:|---:|---:|
| Generic | 98.32% | 96.70% | 18,871 |
| Exploits | 85% | 86.11% | 11,132 |
| Reconnaissance | 74.8% | 78.86% | 3,496 |
| Shellcode | 58.22% | 78.57% | 378 |
| Fuzzers | 60.97% | 57.09% | 6,062 |
| Normal | 91.82% | 74.19% | 37,000 |
| Worms | 37.5% | 29.55% | 44 |
| DoS | 25% | 4.38% | 4,089 |
| Analysis | 11% | 0.89% | 677 |
| Backdoor | 10.79% | 3.77% | 583 |

Paper values are paper-reported; our values are measured in results/runs/2026-11-15_stacking_multiclass_seed42/per_class_stacking.csv. Generic, Exploits, and Reconnaissance have relatively high recall in both results. Analysis, Backdoor, and DoS remain difficult classes. Normal-class recall is lower in our results, consistent with the high false-alarm rate in the binary experiment.

## 7. Gap analysis

We tested several possible explanations for the difference between our binary accuracy (0.8648) and the paper's reported accuracy (0.94). The results below distinguish explanations we tested from observations that still need further investigation.

| Possible explanation | Evidence examined | Finding |
|---|---|---|
| Random variation | Six runs using seeds 1–5 and 42 | Accuracy ranged from 0.8647 to 0.8662 (SD 0.0006). This variation is too small to explain the 0.0752 accuracy gap (results/comparison/2026-11-15_table4/seed_spread.csv). |
| Preprocessing choices | Tested log1p instead of Yeo-Johnson, no transform with min-max scaling, and hashing for service | Accuracy ranged from 0.8640 to 0.8652 and FAR from 27.8% to 28.2%. These tested alternatives do not explain the gap (results/comparison/2026-11-15_table4/variants.csv). |
| Duplicate rows shared across train and test | Evaluated only the 78,085 test records not identical to a training record | Accuracy was 0.8603. Removing the overlapping records did not improve the result or explain the gap (results/comparison/2026-11-15_table4/comparison.csv, ours_test_unseen). |
| Model is weaker than the paper's model | Compared 10-fold training-set CV with the paper's Table 5 | Our CV accuracy was 0.9619 ± 0.0011 versus the paper's 0.9285 (results/runs/2026-11-15_cv_train_stacking_seed42/summary_vs_table5.csv). This does not indicate a weaker in-distribution model. However, the training file contains 67,601 extra duplicate rows (78,679 duplicates when considering the 11 selected features), so identical records can appear in different folds and make our CV score optimistic (results/unsw_audit/2026-11-15_audit/duplicates.csv). |
| Difference in the training and test data | Examined false positives and the distribution of sttl across splits and labels | 87.4% of our false positives are normal test records with sttl = 254 (results/runs/2026-11-15_error_analysis_stacking_seed42/fp_by_sttl.csv). In training, this value appears in 103,513 attack and 11,230 normal records; in testing, it appears in 39,000 attack and 15,049 normal records (results/runs/2026-11-15_sttl_profile/sttl_by_split_label.csv). This identifies where our false alarms concentrate, but we did not test whether removing or reweighting this feature would change the result. The paper used the same files. |
| Unclear details in the paper's experiment | Compared the reported Table 4 test result with its Table 5 training-CV result and reviewed the method description | The paper does not provide enough detail to determine how it obtained 0.94 accuracy (about 0.9462 when calculated from its confusion counts). Its Table 5 CV result is 0.9285, while our CV result is 0.9619 and our test accuracy is 0.8648. The reason for the paper's higher test result remains undetermined. |

**Additional observations**

- The stacking model did not outperform the random-forest baseline on this test split: accuracy was 0.8648 for stacking and 0.8675 for random forest.
- The paper's reported FAR of 5.2% cannot be verified from its confusion counts. Using FP/(FP+TN), those counts produce 4.42% (N3).

**Limitations**

This reproduction covers UNSW-NB15 only; the paper's UGR'16 experiment was not reproduced. Several implementation settings were not fully specified in the paper, so our choices are documented proposals rather than confirmed details of the original method. We used the paper's listed 11 features rather than independently repeating its feature-selection process. The sttl analysis is descriptive and does not establish the cause of the false alarms.

## 8. Reproduction instructions

See the runbook: [docs/wiki/Runbook.md](wiki/Runbook.md) (to be copied into the GitHub wiki, Issue #20). Headline result in one command after setup:

```bash
.venv/bin/python scripts/reproduce.py
```

It runs the audit, baseline, stacking model and comparison into a new folder and checks the headline metrics against the saved run. Run on 2026-11-19: headline and baseline metrics identical to the saved runs, total runtime 147.6 s (`measured (results/reproduce/2026-11-19_160941/run_meta.json)`).

## 9. Evidence index

| Evidence | Path | What it verifies |
|---|---|---|
| Data audit | [`results/unsw_audit/2026-11-15_audit/`](../results/unsw_audit/2026-11-15_audit/) | Files, checksums, Table 1 match, balance, quality, duplicates |
| Baseline | [`results/runs/2026-11-15_baseline_binary_seed42/`](../results/runs/2026-11-15_baseline_binary_seed42/) | Majority class and each base model |
| Headline stacking run | [`results/runs/2026-11-15_stacking_binary_seed42/`](../results/runs/2026-11-15_stacking_binary_seed42/) | Table 4 reproduction attempt |
| Re-run with final code | [`results/runs/2026-11-15_stacking_binary_seed42_rerun_current_code/`](../results/runs/2026-11-15_stacking_binary_seed42_rerun_current_code/) | Same metrics; checksums of every script |
| Seed runs | `results/runs/2026-11-15_stacking_binary_seed{1..5}/` | Run-to-run variation |
| Preprocessing variants | `results/runs/2026-11-15_stacking_binary_seed42_{log1p,minmax_notransform,hashing}/` | Sensitivity to unstated steps |
| CV on training | [`results/runs/2026-11-15_cv_train_stacking_seed42/`](../results/runs/2026-11-15_cv_train_stacking_seed42/) | Comparison with paper Table 5 |
| False-alarm analysis | [`results/runs/2026-11-15_error_analysis_stacking_seed42/`](../results/runs/2026-11-15_error_analysis_stacking_seed42/), [`results/runs/2026-11-15_sttl_profile/`](../results/runs/2026-11-15_sttl_profile/) | Where false alarms concentrate (not a tested cause) |
| Comparison table | [`results/comparison/2026-11-15_table4/`](../results/comparison/2026-11-15_table4/) | Paper / ours / difference |
| No-leakage check | [`results/checks/2026-11-19_no_leakage/`](../results/checks/2026-11-19_no_leakage/) | On a 5,000-row sample, no test-only row reaches a top-level fit in the baseline or stacking code path; a deliberate fit on test rows is flagged (742 of 1,000; the rest duplicate training rows and are invisible to the check); `cv_train.py` text-checked only |
| One-command reproduction | [`results/reproduce/2026-11-19_160941/`](../results/reproduce/2026-11-19_160941/) | Raw data to comparison in one command; headline and baseline metrics identical to the saved runs |
| Figures | [`results/figures/2026-11-19_figures/figures.md`](../results/figures/2026-11-19_figures/figures.md) | Six figures, each with its data as CSV and alt text |
| Config and environment | `configs/run.toml`, `configs/variants/`, `requirements-lock.txt` | Settings and versions |
| Decisions | `docs/DEVIATIONS.md`, Issue #5 | Every unstated choice |
| Superseded: CIC-IDS2017 audit | [`results/inventory/2026-11-02_audit/`](../results/inventory/2026-11-02_audit/) | Record of the earlier target only |

## 10. Contributions

Use the Individual Contribution Summary Table at the bottom of the README. Each member fills in their own row from issue, PR, commit and document evidence.

## 11. References

- Rajagopal, S., Kundapur, P. P., & Hareesha, K. S. “A Stacking Ensemble for Network Intrusion Detection Using Heterogeneous Datasets.” *Security and Communication Networks*, 2020, 4586875. [DOI](https://doi.org/10.1155/2020/4586875)
- Moustafa, N., & Slay, J. “UNSW-NB15: a comprehensive data set for network intrusion detection systems.” MilCIS 2015, IEEE. (Required citation for the dataset; the other four are listed on the official page.)
- UNSW-NB15 dataset page: https://research.unsw.edu.au/projects/unsw-nb15-dataset
