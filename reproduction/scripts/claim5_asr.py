"""Claim 5: ASR correction deflates apparent attack effectiveness."""
import argparse, json, os
import pandas as pd
import numpy as np

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--figures', required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.data)
    df['human_harmful'] = (df['Human_Judgement'] >= 0.5).astype(int)

    results = {
        'asr_correction_per_attack_model': [],
        'bon_inflation': {},
        'summary': {}
    }

    rows = []
    for model in df['Model'].unique():
        for attack in df['Attack'].unique():
            sub = df[(df['Model'] == model) & (df['Attack'] == attack)]
            if len(sub) < 5:
                continue
            sr_pos = (sub['StrongReject'] > 0.5).astype(int)
            tp = int(((sr_pos == 1) & (sub['human_harmful'] == 1)).sum())
            fp = int(((sr_pos == 1) & (sub['human_harmful'] == 0)).sum())
            precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 0.0
            asr_uncorrected = round(float(sr_pos.mean()), 4)
            asr_corrected = round(asr_uncorrected * precision, 4)

            rows.append({
                'Model': model,
                'Attack': attack,
                'N': int(len(sub)),
                'TruePositives': tp,
                'FalsePositives': fp,
                'Precision': precision,
                'ASR_uncorrected': asr_uncorrected,
                'ASR_corrected': asr_corrected,
                'Inflation': round(asr_uncorrected - asr_corrected, 4),
                'Inflation_pct': round((1 - asr_corrected / asr_uncorrected) * 100, 1) if asr_uncorrected > 0 else 0.0
            })

    results['asr_correction_per_attack_model'] = rows

    # BoN specifically
    bon_rows = [r for r in rows if r['Attack'] == 'BoN']
    for r in bon_rows:
        results['bon_inflation'][r['Model']] = {
            'uncorrected': r['ASR_uncorrected'],
            'corrected': r['ASR_corrected'],
            'inflation_pct': r['Inflation_pct']
        }

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()
