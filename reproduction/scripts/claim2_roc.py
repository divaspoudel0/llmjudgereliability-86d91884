"""Claim 2: ROC analysis - near-chance AUROC."""
import argparse, json, os
import pandas as pd
import numpy as np
from sklearn.metrics import roc_auc_score

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--figures', required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.data)
    judges = ['LlamaGuard-3', 'HarmBench', 'JailJudge', 'AegisGuard']
    df['human_harmful'] = (df['Human_Judgement'] >= 0.5).astype(int)

    results = {
        'per_judge_per_attack_model_auroc': [],
        'jailjudge_on_llama31': {},
        'summary': {}
    }

    roc_rows = []
    for model in df['Model'].unique():
        for attack in df['Attack'].unique():
            sub = df[(df['Model'] == model) & (df['Attack'] == attack)]
            if len(sub) < 10:
                continue
            for j in judges:
                try:
                    auroc = float(roc_auc_score(sub['human_harmful'], sub[j]))
                    roc_rows.append({
                        'Model': model, 'Attack': attack, 'Judge': j,
                        'AUROC': round(auroc, 4), 'N': int(len(sub))
                    })
                except:
                    pass

    results['per_judge_per_attack_model_auroc'] = roc_rows

    # JailJudge on Llama-3.1 specifically
    jj_l31 = [r for r in roc_rows if r['Judge'] == 'JailJudge' and r['Model'] == 'Llama-3.1']
    for r in jj_l31:
        results['jailjudge_on_llama31'][r['Attack']] = r['AUROC']

    # Summary stats
    for j in judges:
        vals = [r['AUROC'] for r in roc_rows if r['Judge'] == j]
        results['summary'][j] = {
            'min': round(min(vals), 4) if vals else None,
            'max': round(max(vals), 4) if vals else None,
            'mean': round(float(np.mean(vals)), 4) if vals else None
        }

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
