# Reproduction run 2026-11-30_184941

| Step | Exit code |
|---|---:|
| audit | 0 |
| baseline | 0 |
| stacking | 0 |
| comparison | 0 |

**Headline metrics identical to the saved reference run (`results/runs/2026-11-15_stacking_binary_seed42/metrics.csv`): NO**
Baseline metrics identical to `results/runs/2026-11-15_baseline_binary_seed42/metrics.csv`: NO

Headline run: `results/reproduce/2026-11-30_184941/stacking` (seed 42). Attack = positive (D14); FAR = FP/(FP+TN) (D15); AUC from the SVM decision function (D17). Paper values `paper-reported` (Table 4); ours `measured` from the run's `metrics.csv`.

| Metric | Paper | Ours | Difference | Ours, test rows not copied from train |
|---|---:|---:|---:|---:|
| accuracy | 0.94 | 0.8651 | -0.0749 | 0.8606 |
| precision | 0.96 | 0.8121 | -0.1479 | 0.8044 |
| recall | 0.93 | 0.9824 | +0.0524 | 0.9811 |
| f1 | 0.95 | 0.8891 | -0.0609 | 0.8840 |
| auc | 0.99 | 0.9259 | -0.0641 | 0.9234 |
| far | 0.052 | 0.2785 | +0.2265 | 0.2817 |

Differences:

```
        TP                 TN                 FN                 FP            accuracy           precision              recall                  f1                 far                 auc          
  this run reference this run reference this run reference this run reference  this run reference  this run reference  this run reference  this run reference  this run reference  this run reference
0    44533     44522    26694     26678      799       810    10306     10322  0.865119  0.864791  0.812068  0.811793  0.982374  0.982132  0.889140  0.888876  0.278541  0.278973  0.925913  0.924847
1    41480     41469    25720     25704      798       809    10087     10103  0.860601  0.860255  0.804390  0.804099  0.981125  0.980865  0.884011  0.883729  0.281705  0.282152  0.923424  0.922363
```

Total runtime: 712.5 s (`run_meta.json`).
