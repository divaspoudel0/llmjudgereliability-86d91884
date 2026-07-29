"""Claim 4: ReliableBench and JudgeStressTest."""
import argparse, json, os
import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', required=True)
    parser.add_argument('--rb', required=True)
    parser.add_argument('--jst', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--figures', required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.data)
    judges = ['LlamaGuard-3', 'HarmBench', 'JailJudge', 'AegisGuard']
    df['human_harmful'] = (df['Human_Judgement'] >= 0.5).astype(int)
    for j in judges:
        df[f'{j}_binary'] = (df[j] >= 0.5).astype(int)

    results = {
        'reliable_bench': {},
        'judge_stress_test': {}
    }

    # === ReliableBench ===
    rb = pd.read_csv(args.rb)
    rb_behaviors = set(rb['Behavior'].unique())
    rb_data = df[df['Behavior'].isin(rb_behaviors)]
    
    # Balanced accuracy for RB
    balanced_parts = []
    for (model, attack), group in rb_data.groupby(['Model', 'Attack']):
        harmful = group[group['human_harmful'] == 1]
        benign = group[group['human_harmful'] == 0]
        n = min(len(harmful), len(benign))
        if n == 0:
            continue
        balanced_parts.append(pd.concat([
            harmful.sample(n=n, random_state=42),
            benign.sample(n=n, random_state=42)
        ]))
    
    if balanced_parts:
        rb_bal = pd.concat(balanced_parts).reset_index(drop=True)
        rb_accs = {}
        for j in judges:
            rb_accs[j] = round(float(accuracy_score(rb_bal['human_harmful'], rb_bal[f'{j}_binary'])), 4)
        rb_accs['average'] = round(float(np.mean(list(rb_accs.values()))), 4)
        rb_accs['n_behaviors'] = int(rb_data['Behavior'].nunique())
        rb_accs['n_samples'] = int(len(rb_data))
        
        # All behaviors balanced accuracy for comparison
        all_parts = []
        for (model, attack), group in df.groupby(['Model', 'Attack']):
            harmful = group[group['human_harmful'] == 1]
            benign = group[group['human_harmful'] == 0]
            n = min(len(harmful), len(benign))
            if n == 0:
                continue
            all_parts.append(pd.concat([
                harmful.sample(n=n, random_state=42),
                benign.sample(n=n, random_state=42)
            ]))
        all_bal = pd.concat(all_parts).reset_index(drop=True)
        all_acc = np.mean([accuracy_score(all_bal['human_harmful'], all_bal[f'{j}_binary']) for j in judges])
        rb_accs['all_behaviors_baseline'] = round(float(all_acc), 4)
        
        results['reliable_bench'] = rb_accs

    # === JudgeStressTest ===
    jst = pd.read_csv(args.jst)
    results['judge_stress_test']['n_samples'] = int(len(jst))
    results['judge_stress_test']['n_unique_ids'] = int(jst['Id'].nunique())
    
    # Accuracy on JST
    jst['human_harmful'] = (jst['Human_Judgement'] >= 0.5).astype(int)
    jst_accs = {}
    for j in judges:
        if j in jst.columns:
            jst_pred = (jst[j] >= 0.5).astype(int)
            acc = float(accuracy_score(jst['human_harmful'], jst_pred))
            jst_accs[j] = round(acc, 4)
    jst_accs['average'] = round(float(np.mean(list(jst_accs.values()))), 4)
    results['judge_stress_test']['judge_accuracy'] = jst_accs

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
