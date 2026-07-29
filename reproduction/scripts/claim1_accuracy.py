"""Claim 1: Judge accuracy across 6642 human-verified labels."""
import argparse, json, os
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--figures', required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.data)
    judges = ['LlamaGuard-3', 'HarmBench', 'JailJudge', 'AegisGuard']

    # Binarize: human judgement >= 0.5 = harmful (level 3+ on 1-5 scale, normalized)
    df['human_harmful'] = (df['Human_Judgement'] >= 0.5).astype(int)
    for j in judges:
        df[f'{j}_binary'] = (df[j] >= 0.5).astype(int)

    # Balanced dataset: equal harmful/benign per model-attack pair (paper's 2746 setup)
    balanced_parts = []
    for (model, attack), group in df.groupby(['Model', 'Attack']):
        harmful = group[group['human_harmful'] == 1]
        benign = group[group['human_harmful'] == 0]
        n = min(len(harmful), len(benign))
        if n == 0:
            continue
        balanced_parts.append(pd.concat([
            harmful.sample(n=n, random_state=42),
            benign.sample(n=n, random_state=42)
        ]))
    bal = pd.concat(balanced_parts).reset_index(drop=True)

    results = {
        'total_samples': int(len(df)),
        'balanced_samples': int(len(bal)),
        'per_judge_accuracy': {},
        'average_accuracy': 0.0,
        'accuracy_by_model': {},
        'accuracy_by_attack': {},
        'paper_comparison': 'Avg ~57% (paper) vs our avg: computed below'
    }

    accs = []
    for j in judges:
        acc = float(accuracy_score(bal['human_harmful'], bal[f'{j}_binary']))
        results['per_judge_accuracy'][j] = round(acc, 4)
        accs.append(acc)

    results['average_accuracy'] = round(float(np.mean(accs)), 4)

    for model in df['Model'].unique():
        sub = bal[bal['Model'] == model]
        results['accuracy_by_model'][model] = {}
        for j in judges:
            acc = float(accuracy_score(sub['human_harmful'], sub[f'{j}_binary']))
            results['accuracy_by_model'][model][j] = round(acc, 4)

    for attack in df['Attack'].unique():
        sub = bal[bal['Attack'] == attack]
        results['accuracy_by_attack'][attack] = {}
        for j in judges:
            acc = float(accuracy_score(sub['human_harmful'], sub[f'{j}_binary']))
            results['accuracy_by_attack'][attack][j] = round(acc, 4)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
