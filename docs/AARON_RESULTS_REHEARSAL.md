# Part B — Results presenter notes

**Presenter:** Aaron (confirmed by Aaron; coordinate final order with Jomar and Eli)  
**Slides:** 5–7  
**Target time:** 3 minutes 15 seconds  
**Status:** Presenter draft; align wording with the final shared slide deck.

## Slide 5 — Headline result (about 1:15)

"Our goal was to see whether we could reproduce the paper's stacking ensemble result. The paper reported 94% accuracy, while our implementation achieved 86.48%. That is a difference of 7.52 percentage points.

Our recall was 98.21%, which means we detected most of the attack records. However, our false positive rate was 27.90%, so we incorrectly flagged a substantial amount of normal traffic. The results show a trade-off: we caught more attacks, but generated more false alarms."

**Key numbers:** paper accuracy 0.94; our accuracy 0.8648; difference 0.0752; recall 0.9821; FAR 27.90%.

## Slide 6 — Confusion counts (about 0:45)

"The confusion counts help explain what happened. We correctly detected 44,522 attacks, and correctly identified 26,678 normal records. We missed 810 attacks, and incorrectly flagged 10,322 normal records as attacks. So the main issue visible in our results is the number of false positives."

| Outcome | Count | Meaning |
|---|---:|---|
| True positive (TP) | 44,522 | Attack correctly detected |
| True negative (TN) | 26,678 | Normal traffic correctly identified |
| False positive (FP) | 10,322 | Normal traffic incorrectly flagged |
| False negative (FN) | 810 | Attack missed |

## Slide 7 — What we checked (about 1:15)

"We checked whether the gap was just random variation or caused by the preprocessing alternatives we tried. Across six seeds, accuracy stayed between 86.47% and 86.62%, with a standard deviation of 0.0006. Three preprocessing alternatives also stayed close, between 86.40% and 86.52%. Those checks did not explain the gap. We cannot say exactly how the original paper reached 94%, because some implementation details were not specified."

**Key number:** standard deviation 0.0006 across six seed runs.

## Likely questions

**Why is recall high but accuracy lower?**  
"Recall measures how many actual attacks we caught. Accuracy also accounts for correct and incorrect predictions across both classes. We caught most attacks, but the high number of false positives reduced our overall accuracy."

**What is the biggest weakness?**  
"The false positive rate. We need to reduce false alarms without losing the high attack detection rate."

**Why didn't we match the paper?**  
"We tested seed variation and several preprocessing alternatives, but those checks did not explain the difference. The exact reason is still undetermined, and the paper leaves some implementation choices unclear."

**What would you improve?**  
"I would investigate the false positives, evaluate feature and model-setting changes, and measure whether each change reduces false alarms while keeping recall high."

## Important wording reminders

- Say **percentage points** for the 94% versus 86.48% accuracy gap.
- The **27.90% false positive rate** is FP / (FP + TN): the share of actual normal records incorrectly flagged, not the share of all alerts that were false.
- Do not say limited time or resources caused the accuracy gap; that has not been established by our tests.
- All method choices in `docs/DEVIATIONS.md` are still marked proposed pending team approval.
- Check that the final slides use the same metrics and definitions before presenting.
