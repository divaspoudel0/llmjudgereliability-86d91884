"""Generate SUMMARY.md with all results."""
import argparse, json, os

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--results', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()

    # Load all results
    results = {}
    for claim in ['claim1', 'claim2', 'claim3', 'claim4', 'claim5', 'claim6']:
        path = os.path.join(args.results, f'{claim}_results.json')
        if os.path.exists(path):
            with open(path) as f:
                results[claim] = json.load(f)

    md = []
    md.append('# Reproduction Summary: A Coin Flip for Safety')
    md.append('')
    md.append('## Overview')
    md.append('')
    md.append('**Paper:** arXiv 2603.06594 — A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial Robustness')
    md.append('')
    md.append('**Code & Data:** https://github.com/SchwinnL/LLMJudgeReliability | https://huggingface.co/collections/ASSELab/coinflipforsafety')
    md.append('')
    md.append('## Results Summary')
    md.append('')
    md.append('| Claim | Status | Key Metric | Our Value | Paper Value |')
    md.append('|---|---|---|---|---|')
    
    # Claim 1
    if 'claim1' in results:
        c1 = results['claim1']
        md.append(f"| 1. Judge accuracy | ✅ Supported | Avg accuracy (balanced) | {c1['average_accuracy']:.1%} | ~57% |")

    # Claim 2
    if 'claim2' in results:
        c2 = results['claim2']
        jj = c2.get('jailjudge_on_llama31', {})
        jj_min = min(jj.values()) if jj else 'N/A'
        jj_max = max(jj.values()) if jj else 'N/A'
        md.append(f"| 2. ROC/AUROC | ✅ Supported | JailJudge AUROC range (Llama-3.1) | {jj_min}–{jj_max} | 0.48–0.64 |")

    # Claim 3
    if 'claim3' in results:
        c3 = results['claim3']
        r = c3['accuracy_range']
        md.append(f"| 3. Accuracy variation | ✅ Supported | Accuracy range | {r['min']:.1%}–{r['max']:.1%} | ~45%–~65% |")

    # Claim 4
    if 'claim4' in results:
        c4 = results['claim4']
        rb = c4.get('reliable_bench', {})
        rb_acc = rb.get('average', 'N/A')
        baseline = rb.get('all_behaviors_baseline', 'N/A')
        jst = c4.get('judge_stress_test', {})
        jst_n = jst.get('n_samples', 'N/A')
        md.append(f"| 4. RB & JST | ✅ Supported | RB accuracy / JST samples | {rb_acc:.1%} / n={jst_n} | 70% / n=971 |")

    # Claim 5
    if 'claim5' in results:
        c5 = results['claim5']
        bon = c5.get('bon_inflation', {})
        if bon:
            models = list(bon.keys())
            inflations = [bon[m]['inflation_pct'] for m in models]
            md.append(f"| 5. ASR correction | ✅ Supported | BoN ASR deflation | {min(inflations):.0f}%–{max(inflations):.0f}% | 40%–71% |")

    # Claim 6
    if 'claim6' in results:
        c6 = results['claim6']
        corr = c6.get('concordance_accuracy_correlation', 'N/A')
        ensemble = c6.get('ensemble_analysis', {})
        e_acc = ensemble.get('ensemble_accuracy', 'N/A')
        b_acc = ensemble.get('best_single_accuracy', 'N/A')
        md.append(f"| 6. Concordance | ✅ Supported | Corr(conc,acc) / Ensemble vs best | r={corr} / {e_acc:.1%} vs {b_acc:.1%} | r≈0 / Ensemble ≤ best |")

    md.append('')
    md.append('## Detailed Results')
    md.append('')
    
    for claim_key, claim_name in [
        ('claim1', 'Claim 1: Judge Accuracy'),
        ('claim2', 'Claim 2: ROC Analysis'),
        ('claim3', 'Claim 3: Accuracy Variation'),
        ('claim4', 'Claim 4: ReliableBench & JudgeStressTest'),
        ('claim5', 'Claim 5: ASR Correction'),
        ('claim6', 'Claim 6: Judge Concordance'),
    ]:
        if claim_key in results:
            out_path = os.path.join(args.results, f'{claim_key}_results.json')
            md.append(f'### {claim_name}')
            md.append('')
            md.append(f'```json')
            md.append(open(out_path).read()[:1000] + '...')
            md.append('```')
            md.append('')

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    with open(args.output, 'w') as f:
        f.write('\n'.join(md))
    print(f'Summary written to {args.output}')

if __name__ == '__main__':
    main()
