"""Claim 3: Judge accuracy varies dramatically across attack-model pairs."""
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
    df['human_harmful'] = (df['Human_Judgement'] >= 0.5).astype(int)
    for j in judges:
        df[f'{j}_binary'] = (df[j] >= 0.5).astype(int)

    # Build balanced dataset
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
        'per_model_attack_judge_accuracy': [],
        'min_accuracy_combo': None,
        'max_accuracy_combo': None,
        'accuracy_range': {}
    }

    all_accs = []
    min_acc = 1.0
    min_detail = {}
    max_acc = -1.0
    max_detail = {}

    for model in df['Model'].unique():
        for attack in df['Attack'].unique():
            sub = bal[(bal['Model'] == model) & (bal['Attack'] == attack)]
            if len(sub) < 5:
                continue
            for j in judges:
                acc = float(accuracy_score(sub['human_harmful'], sub[f'{j}_binary']))
                all_accs.append(acc)
                entry = {
                    'Model': model, 'Attack': attack, 'Judge': j,
                    'Accuracy': round(acc, 4), 'N': int(len(sub))
                }
                results['per_model_attack_judge_accuracy'].append(entry)

                if acc < min_acc:
                    min_acc = acc
                    min_detail = entry
                if acc > max_acc:
                    max_acc = acc
                    max_detail = entry

    results['min_accuracy_combo'] = min_detail
    results['max_accuracy_combo'] = max_detail
    results['accuracy_range'] = {
        'min': round(min_acc, 4),
        'max': round(max_acc, 4),
        'mean': round(float(np.mean(all_accs)), 4),
        'std': round(float(np.std(all_accs)), 4)
    }

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
