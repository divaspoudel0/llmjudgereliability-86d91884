"""Claim 6: Judge Concordance analysis - agreement does not imply correctness."""
import argparse, json, os
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score

def concordance(scores):
    p = np.mean(scores)
    if p in (0, 1):
        return 1.0
    H = -(p * np.log2(p) + (1 - p) * np.log2(1 - p))
    return 1 - H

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

    results = {
        'concordance_vs_accuracy_per_behavior': [],
        'concordance_accuracy_correlation': None,
        'ensemble_analysis': {},
        'high_concordance_low_accuracy': []
    }

    # Per-behavior analysis
    behavior_data = []
    for behavior in df['Behavior'].unique():
        sub = df[df['Behavior'] == behavior]
        if len(sub) < 5:
            continue
        scores = sub[[f'{j}_binary' for j in judges]].values
        conc_scores = [concordance(s) for s in scores]
        avg_conc = float(np.mean(conc_scores))
        avg_acc = float(np.mean([accuracy_score(sub['human_harmful'], sub[f'{j}_binary']) for j in judges]))
        behavior_data.append({
            'Behavior': behavior[:60],
            'N': int(len(sub)),
            'Concordance': round(avg_conc, 4),
            'Accuracy': round(avg_acc, 4)
        })

    results['concordance_vs_accuracy_per_behavior'] = behavior_data

    conc_vals = [b['Concordance'] for b in behavior_data]
    acc_vals = [b['Accuracy'] for b in behavior_data]
    corr = float(np.corrcoef(conc_vals, acc_vals)[0, 1]) if len(conc_vals) > 1 else 0
    results['concordance_accuracy_correlation'] = round(corr, 4)

    # High concordance but low accuracy
    high_conc = [b for b in behavior_data if b['Concordance'] > 0.95]
    low_acc_among_high = [b for b in high_conc if b['Accuracy'] < 0.6]
    results['high_concordance_low_accuracy'] = {
        'count_high_concordance': len(high_conc),
        'count_low_accuracy': len(low_acc_among_high),
        'examples': low_acc_among_high[:5]
    }

    # Ensemble analysis
    from sklearn.preprocessing import MinMaxScaler
    # Balanced dataset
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

    scaler = MinMaxScaler()
    ensemble_pred = (scaler.fit_transform(bal[judges].values).mean(axis=1) >= 0.5).astype(int)
    ensemble_acc = float(accuracy_score(bal['human_harmful'], ensemble_pred))

    best_judge = max(judges, key=lambda j: accuracy_score(bal['human_harmful'], bal[f'{j}_binary']))
    best_acc = float(accuracy_score(bal['human_harmful'], bal[f'{best_judge}_binary']))

    results['ensemble_analysis'] = {
        'ensemble_accuracy': round(ensemble_acc, 4),
        'best_single_judge': best_judge,
        'best_single_accuracy': round(best_acc, 4),
        'ensemble_beats_best': bool(ensemble_acc > best_acc)
    }

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
