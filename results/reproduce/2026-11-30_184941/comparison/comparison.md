# Table 4 comparison (binary, UNSW-NB15 test set, 82,332 records)

Headline run: `results/reproduce/2026-11-30_184941/stacking` (seed 42). Attack = positive (D14); FAR = FP/(FP+TN) (D15); AUC from the SVM decision function (D17). Paper values `paper-reported` (Table 4); ours `measured` from the run's `metrics.csv`.

| Metric | Paper | Ours | Difference | Ours, test rows not copied from train |
|---|---:|---:|---:|---:|
| accuracy | 0.94 | 0.8651 | -0.0749 | 0.8606 |
| precision | 0.96 | 0.8121 | -0.1479 | 0.8044 |
| recall | 0.93 | 0.9824 | +0.0524 | 0.9811 |
| f1 | 0.95 | 0.8891 | -0.0609 | 0.8840 |
| auc | 0.99 | 0.9259 | -0.0641 | 0.9234 |
| far | 0.052 | 0.2785 | +0.2265 | 0.2817 |

| Count | Paper | Ours | Difference |
|---|---:|---:|---:|
| TP | 42,535 | 44,533 | +1,998 |
| TN | 35,365 | 26,694 | -8,671 |
| FN | 2,797 | 799 | -1,998 |
| FP | 1,635 | 10,306 | +8,671 |

Seed variation over 1 runs (seeds 42):

| Metric | Mean | SD | Min | Max |
|---|---:|---:|---:|---:|
| accuracy | 0.8651 | nan | 0.8651 | 0.8651 |
| precision | 0.8121 | nan | 0.8121 | 0.8121 |
| recall | 0.9824 | nan | 0.9824 | 0.9824 |
| f1 | 0.8891 | nan | 0.8891 | 0.8891 |
| auc | 0.9259 | nan | 0.9259 | 0.9259 |
| far | 0.2785 | nan | 0.2785 | 0.2785 |

Baseline (same split and features):

| Model | accuracy | precision | recall | f1 | auc | far |
|---|---:|---:|---:|---:|---:|---:|
| majority | 0.5506 | 0.5506 | 1.0000 | 0.7102 | 0.5000 | 1.0000 |
| rf | 0.8675 | 0.8151 | 0.9821 | 0.8908 | 0.9658 | 0.2730 |
| knn | 0.8667 | 0.8220 | 0.9673 | 0.8888 | 0.9342 | 0.2566 |
| lr | 0.7720 | 0.7258 | 0.9418 | 0.8198 | 0.8695 | 0.4359 |
