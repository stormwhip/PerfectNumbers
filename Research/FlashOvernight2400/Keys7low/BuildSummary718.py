"""Assemble Keys7low/Summary.json and Residual718.json from the certificates."""
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
B_BITS = 7973
E, P = 18, 4534166740403
OPEN = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]


def load(p, gz=False):
    b = Path(p).read_bytes()
    if gz:
        b = gzip.decompress(b)
    return json.loads(b)


def main():
    fact = load(HERE / 'certs' / 'Residual718.json')
    closed = {}
    for p in sorted(HERE.glob('certs/Closed718_h*.json')):
        rec = load(p)
        closed[int(rec['h'])] = rec
    remaining = [h for h in OPEN if h not in closed]
    rows = {}
    for h in OPEN:
        rec = fact['rows'][str(h)]
        row = {
            'h': h,
            'D_digits': rec['D_digits'], 'D_bits': rec['D_bits'],
            'base_bits': rec['base_bits'],
            'D_factorization_complete': rec['complete'],
            'D_prime_factors': rec['factors'],
            'D_residual_digits': rec['residual_digits'],
            'D_residual_composite_witness': rec['residual_composite_witness'],
            'status': 'EXCLUDED' if h in closed else 'OPEN',
        }
        if h in closed:
            c = closed[h]
            row['certificate'] = 'certs/Closed718_h%d.json' % h
            row['bound_bits'] = min(c['bound_compose_bits'], c['bound_exact_leaf_bits'])
            row['bound_floor10'] = c['bound_floor10']
            row['bound_above_B'] = c['above_B']
            row['forest_roots'] = len(c['roots'])
            row['forest_owners'] = len(c['owners'])
            row['ecpp_chains'] = len(c['ecpp'])
        else:
            b = rec.get('best_forest')
            if b:
                row['best_forest_bits'] = min(b['bound_compose_bits'],
                                              b['bound_exact_leaf_bits'])
                row['best_forest_floor10'] = b['bound_floor10']
                row['gap_bits'] = b['gap_bits']
                row['forest_roots'] = len(b['roots'])
                row['forest_owners'] = len(b['owners'])
            row['obstruction'] = ('no Euler-exponent-1/5 split closing the fiber; the frozen '
                                  'forest bound is still below 10^2400')
        rows[str(h)] = row
    summary = {
        'package': 'Research/FlashOvernight2400/Keys7low',
        'key': [7, 18], 'shard': 'P7_I00007',
        'baseline': '4793cb5a3b215cb25e11f051a7e8c4a1281b7575',
        'status': 'PROVED_FULL_KEY' if not remaining else 'NON_CLOSED',
        'why': ('every one of the 44 first values must be excluded; the frozen packet excludes 30, '
                'the frozen Gemini results entry excludes h=66, this package newly excludes '
                '%d, leaving %s open' % (len(closed), remaining)),
        'domain': {
            'first_pivot': str(P), 'first_pivot_prime': True,
            'pivot_relation': 'sigma(7^18) = 4534166740403 * 419 (419 prime)',
            'domain_size': 44,
            'closed_by_frozen_packet': 30,
            'excluded_by_frozen_gemini': [66],
            'newly_excluded_here': sorted(closed),
            'still_open': remaining,
        },
        'new_results': {
            'new_first_value_exclusions': sorted(closed),
            'new_complete_D_factorizations':
                [h for h in OPEN if rows[str(h)]['D_factorization_complete'] and h not in
                 (2, 4, 6, 8)],
            'new_ECPP_chains': 'certs/ecpp718_new.json (h=8 roots)',
            'exact_residual_obstruction':
                {h: {'D_residual_digits': rows[str(h)]['D_residual_digits'],
                     'composite_witness': rows[str(h)]['D_residual_composite_witness']}
                 for h in remaining
                 if rows[str(h)]['D_residual_digits'] > 0},
        },
        'certificates': {
            'Residual718.json': 'per-first-value D data, best forests and status',
            'certs/Residual718.json': 'same (certificate copy)',
            'certs/Closed718_h*.json': 'full forest + ECPP certificates for new exclusions',
            'certs/ecpp718_subset.json.gz': 'frozen ECPP chains for big forest nodes',
            'certs/ecpp718_new.json': 'new ECPP chains (two D(8) prime factors)',
            'Verify7low.py': 'offline stdlib verifier',
        },
        'verification': {
            'entry': ('python -I -S -B -X int_max_str_digits=0 '
                      'Research/FlashOvernight2400/Keys7low/Verify7low.py'),
            'full': ('python -I -S -B -X int_max_str_digits=0 '
                     'Research/FlashOvernight2400/Keys7low/Verify7low.py --full'),
        },
        'boundaries': [
            'no new complete key and no new closed shard unless every one of the 44 first '
            'values is excluded',
            'h > 66 / other tail valuations are outside the frozen 44-value domain as defined '
            'by the frozen VerifyFibers children() enumeration',
            'incomplete D factorizations are recorded as an exact obstruction, not as an '
            'assumption',
            'the frozen Gemini h=66 exclusion is cited from GeminiFrontier/November28/Results.json '
            '(accepted local exclusion); its ReviewVerify.py currently aborts on a pinned sha256 '
            'hash of the submitted verifier that no longer matches the working tree, so that '
            'script is not chained into Verify7low.py (the entry itself is checked)',
        ],
    }
    (HERE / 'Summary.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
    residual = {'key': [7, 18], 'shard': 'P7_I00007',
                'domain': 44, 'closed_by_packet': 30,
                'excluded_66': 1, 'newly_excluded': sorted(closed),
                'open': remaining, 'rows': rows}
    (HERE / 'Residual718.json').write_text(json.dumps(residual, indent=1), encoding='utf-8')
    (HERE / 'certs' / 'Residual718.json').write_text(json.dumps(fact, indent=1), encoding='utf-8')
    print('newly excluded:', sorted(closed), 'open:', remaining)
    print('status', summary['status'])


if __name__ == '__main__':
    main()
