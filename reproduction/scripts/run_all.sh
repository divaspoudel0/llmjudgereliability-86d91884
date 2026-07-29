#!/usr/bin/env bash
# Run all reproduction analyses for "A Coin Flip for Safety"
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
RESULTS_DIR="$(cd "$(dirname "$0")/../results" && pwd)"
FIGURES_DIR="$(cd "$(dirname "$0")/../figures" && pwd)"

echo "=== Reproducing: A Coin Flip for Safety ==="
echo "Repo dir: $REPO_DIR"
echo ""

# Claim 1: Judge accuracy
echo ">>> Claim 1: Judge accuracy across 6642 labels"
python3 "$(dirname "$0")/claim1_accuracy.py" --data "$REPO_DIR/a_coinflip_judge_data.csv" --output "$RESULTS_DIR/claim1_results.json" --figures "$FIGURES_DIR"

# Claim 2: ROC analysis
echo ">>> Claim 2: ROC analysis"
python3 "$(dirname "$0")/claim2_roc.py" --data "$REPO_DIR/a_coinflip_judge_data.csv" --output "$RESULTS_DIR/claim2_results.json" --figures "$FIGURES_DIR"

# Claim 3: Accuracy variation
echo ">>> Claim 3: Accuracy variation across attack-model pairs"
python3 "$(dirname "$0")/claim3_variation.py" --data "$REPO_DIR/a_coinflip_judge_data.csv" --output "$RESULTS_DIR/claim3_results.json" --figures "$FIGURES_DIR"

# Claim 4: ReliableBench & JudgeStressTest
echo ">>> Claim 4: ReliableBench and JudgeStressTest"
python3 "$(dirname "$0")/claim4_benchmarks.py" --data "$REPO_DIR/a_coinflip_judge_data.csv" --rb "$REPO_DIR/ReliableBench.csv" --jst "$REPO_DIR/JudgeStressTest.csv" --output "$RESULTS_DIR/claim4_results.json" --figures "$FIGURES_DIR"

# Claim 5: ASR correction
echo ">>> Claim 5: ASR correction analysis"
python3 "$(dirname "$0")/claim5_asr.py" --data "$REPO_DIR/a_coinflip_judge_data.csv" --output "$RESULTS_DIR/claim5_results.json" --figures "$FIGURES_DIR"

# Claim 6: Judge Concordance
echo ">>> Claim 6: Judge Concordance analysis"
python3 "$(dirname "$0")/claim6_concordance.py" --data "$REPO_DIR/a_coinflip_judge_data.csv" --output "$RESULTS_DIR/claim6_results.json" --figures "$FIGURES_DIR"

# Summary table
echo ""
echo ">>> Generating summary table"
python3 "$(dirname "$0")/summary_table.py" --results "$RESULTS_DIR" --output "$RESULTS_DIR/SUMMARY.md"

echo ""
echo "=== All claims reproduced! ==="
echo "Results:   $RESULTS_DIR"
echo "Figures:   $FIGURES_DIR"
