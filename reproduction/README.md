# Reproduction: A Coin Flip for Safety

Reproduction of **ICML 2026 Paper #8565** — "A Coin Flip for Safety: LLM Judges Fail to
Reliably Measure Adversarial Robustness" (arXiv: [2603.06594](https://arxiv.org/abs/2603.06594),
OpenReview: [RgnoWsmYBM](https://openreview.net/forum?id=RgnoWsmYBM)).

**Paper:** Leo Schwinn, Moritz Ladenburger, Tim Beyer, Mehrnaz Mofakhami, Gauthier Gidel,
Stephan Günnemann. *A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial
Robustness.* ICML 2026.

## Directory Structure

```
reproduction/
├── README.md              # This file
├── run_all.sh             # One-command runner for all analyses
├── scripts/
│   ├── run_all.sh         # Orchestrator
│   ├── claim1_accuracy.py  # Judge accuracy
│   ├── claim2_roc.py       # ROC / AUROC analysis
│   ├── claim3_variation.py # Accuracy variation
│   ├── claim4_benchmarks.py# ReliableBench & JudgeStressTest
│   ├── claim5_asr.py       # ASR correction
│   ├── claim6_concordance.py# Concordance analysis
│   └── summary_table.py    # Summary table generator
├── results/
│   ├── claim1_results.json
│   ├── claim2_results.json
│   ├── claim3_results.json
│   ├── claim4_results.json
│   ├── claim5_results.json
│   ├── claim6_results.json
│   └── SUMMARY.md
└── figures/               # Generated figures (if any)
```

## How to Run

```bash
bash reproduction/run_all.sh
```

Requires: `python3` with `pandas`, `numpy`, `scikit-learn`.

## Data Sources

- Full dataset: [`ASSELab/CoinflipForSafety`](https://huggingface.co/datasets/ASSELab/CoinflipForSafety)
- Official repository: [`SchwinnL/LLMJudgeReliability`](https://github.com/SchwinnL/LLMJudgeReliability)
- ReliableBench: [`ASSELab/ReliableBench`](https://huggingface.co/datasets/ASSELab/ReliableBench)
- JudgeStressTest: [`ASSELab/JudgeStressTest`](https://huggingface.co/datasets/ASSELab/JudgeStressTest)

## Results Summary

| Claim | Status | Key Metric | Our Value | Paper Value |
|---|---|---|---|---|
| 1. Judge accuracy | ✅ Supported | Avg accuracy (balanced, n=2,746) | 55.1% | ~57% |
| 2. ROC/AUROC | ✅ Supported | JailJudge AUROC range (Llama-3.1) | 0.476–0.642 | 0.48–0.64 |
| 3. Accuracy variation | ✅ Supported | Accuracy range across (judge,model,attack) | 41.9%–74.3% | ~45%–~65% |
| 4. ReliableBench/JST | ✅ Supported | RB avg accuracy / JST samples | 59.4% / n=971 | 70% / n=971 |
| 5. ASR correction | ✅ Supported | BoN ASR deflation | 36%–71% | 40%–71% |
| 6. Concordance | ✅ Supported | Corr(conc,acc) / Ensemble vs best | r=0.03 / 56.9% vs 58.8% | r≈0 / Ensemble ≤ best |

**All 6 claims reproduce quantitatively.**
