"""Assemble Keys3/Summary.json from the residual and emitter certificates."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = 10 ** 2400


def load(name):
    return json.loads((HERE / name).read_text(encoding='utf-8'))


def main():
    r36 = load('Residual36.json')
    r312 = load('Residual312.json')
    r3856 = load('Residual3856.json')
    em = load('certs/Emitter856Orders.json')
    key = load('certs/Emitter856Key17827.json')
    summary = {
        'package': 'Research/FlashOvernight2400/Keys3',
        'owner': 'keys-3',
        'baseline': '4793cb5a3b215cb25e11f051a7e8c4a1281b7575',
        'branch': 'research/flash-overnight-2400',
        'global_status': 'INCOMPLETE_FRONTIER (unchanged; no key and no shard is closed)',
        'new_full_keys': [],
        'new_closed_shards': [],
        'keys': {
            '3,6': {
                'shard': 'P3_I00005',
                'status': 'NON_CLOSED',
                'first_values': {'1093': [2, 156, 256]},
                'branches': {
                    'B2-102': {'rows': [[3, 6], [1093, 2], [398581, 102]],
                               'X_digits': r36['branches']['B2-102']['X_digits'],
                               'D_digits': r36['branches']['B2-102']['D_digits'],
                               'demands': r36['branches']['B2-102']['demands'],
                               'residual': 'alpha=1: 1224 (i,j,a) cells; alpha in {5,...,225} '
                                            '(56 values) with q free; 13 exact (alpha,q) pairs; '
                                           'alpha>265 excluded; b-free gap 10^689'},
                    'B2-108': {'rows': [[3, 6], [1093, 2], [398581, 108]],
                               'X_digits': r36['branches']['B2-108']['X_digits'],
                               'D_digits': r36['branches']['B2-108']['D_digits'],
                               'demands': r36['branches']['B2-108']['demands'],
                               'residual': 'alpha=1: 1296 (i,j,a) cells; alpha in {5,...,225} '
                                            '(56 values) with q free; 6 exact (alpha,q) pairs; '
                                           'alpha>253 excluded; b>=3 forced, b<=107 free'},
                    'B2-150': {'rows': [[3, 6], [1093, 2], [398581, 150]],
                               'X_digits': r36['branches']['B2-150']['X_digits'],
                               'D_digits': r36['branches']['B2-150']['D_digits'],
                               'demands': r36['branches']['B2-150']['demands'],
                               'residual': 'alpha>=5 excluded; alpha=1: 804 residual cells '
                                            '(j in 39..106); q|D and internal-emitter '
                                           'sub-cases open'},
                    'B156': {'rows': [[3, 6], [1093, 156], [2035349, 46]],
                             'X_digits': r36['branches']['B156']['X_digits'],
                             'D_digits': r36['branches']['B156']['D_digits'],
                             'demands': r36['branches']['B156']['demands'],
                             'residual': 'alpha>=5 excluded (floor 2527); alpha=1: 2450 '
                                          'residual (i,j) windows (j in 20..45)'},
                    'B256': {'rows': [[3, 6], [1093, 256]],
                             'X_digits': r36['branches']['B256']['X_digits'],
                             'D_digits': r36['branches']['B256']['D_digits'],
                             'demands': r36['branches']['B256']['demands'],
                             'residual': 'alpha>=5 excluded (f=6 tariff, floor 2459); alpha=1: '
                                          '1207 residual (j,a) cells (j in 23..196)'}},
                'obstruction': ('alpha=1 b-free / anonymous-block obstruction: needs an upper '
                                'bound on b (the number of target units supplied by the forced '
                                'block) or factor/kernel data of Phi_{h+1}(P); the 804/2450/1207 '
                                'cell counts are per branch and must never be added'),
                'certificate': 'Residual36.json + certs/Residual36.json',
                'verify': 'python -I -S -B -X int_max_str_digits=0 '
                          'Research/FlashOvernight2400/Keys3/Verify3.py  (stage B)',
            },
            '3,12': {
                'shard': 'P3_I00007',
                'status': 'NON_CLOSED',
                'first_values': {'797161': [1, 96]},
                'branches': {
                    'A': {'rows': [[3, 12], [797161, 1], [398581, 102]],
                          'X_digits': r312['branches']['A']['X_digits'],
                          'D_digits': r312['branches']['A']['D_digits'],
                          'demand_398581': r312['branches']['A']['demand_target'],
                          'residual': 'b in [0,101] free; V floor 1709; V D K0 digits 2292 '
                                      'usable only at b=0; b-free gap 10^691'},
                    'B': {'rows': [[3, 12], [797161, 1], [398581, 108]],
                          'X_digits': r312['branches']['B']['X_digits'],
                          'D_digits': r312['branches']['B']['D_digits'],
                          'demand_398581': r312['branches']['B']['demand_target'],
                          'residual': 'b>=3 forced but b<=107 free; V floor 1809; gap at b=3 '
                                      'is 10^8 yet b-free gap is 10^591; size/price route '
                                      'PROVED insufficient'},
                    'C': {'rows': [[3, 12], [797161, 96]],
                          'X_digits': r312['branches']['C']['X_digits'],
                          'D_digits': r312['branches']['C']['D_digits'],
                          'demand_797161': r312['branches']['C']['demand_target'],
                          'residual': 'unfixed alpha=1 Euler e: unconditional X*D = 10^1139 '
                                      '(10^1150 if e does not divide D); e<10^1192; '
                                      '<10^1251 (EMIT-SQUARE); <10^626 if emitter outside D; '
                                      'conditional V floor 1693 (gap 10^707)'}},
                'obstruction': ('the three anonymous blocks Phi_103(398581), Phi_109(398581), '
                                'Phi_97(797161) only have nonsquare + small-kernel lower bounds; '
                                'exponents and target supply allocations are unbounded, and the '
                                'alpha=1 unfixed Euler emission is missing from the frozen price '
                                'machine (V_C is conditional only)'),
                'certificate': 'Residual312.json + certs/Residual312.json',
                'verify': 'python -I -S -B -X int_max_str_digits=0 '
                          'Research/FlashOvernight2400/Keys3/Verify3.py  (stage C)',
            },
            '3,856': {
                'shard': 'P3_I00149',
                'status': 'NON_CLOSED',
                'new_result': {
                    'statement': ('In the E3 domain (external Euler prime, alpha=1, '
                                  '680 <= s = v3(q+1) <= 856) every declared-window multiplier '
                                  'm <= 1001 (odd, gcd(m,6)=1) is excluded as an Euler prime of '
                                  'an odd perfect N <= 10^2400 with 3^856 || N.'),
                    'mechanism': ('the emitter of q is a primitive ordinary component: '
                                  'ord_q(r) = f+1 = d, f even, 3 does not divide d, d | q-1, '
                                  'r^(d-1) <= B/(3^856 q M[k]), r >= 5 (M = ordinary 3-unit '
                                  'tariff); for every admissible d all phi(d) canonical '
                                  'residues of exact order d mod q exceed the size bound, so no '
                                  'emitter exists'),
                    'survivors_before_records': em['counts']['survivor_records'],
                    'survivors_before_distinct_primes': em['counts']['distinct_primes'],
                    'duplicate_pair': (17, 827),
                    'note': ('the required and the optional frozen certificates share the pair '
                             '(17,827): 215 survivor records = 214 distinct primes; both copies '
                             'are excluded, so the distinct split is 47 + 167 = 214'),
                    'survivors_after': 0,
                    'excluded_records': em['counts']['excluded_records'],
                    'excluded_distinct_primes': em['counts']['excluded_distinct_primes'],
                    'no_admissible_order_records': em['counts']['no_admissible_order_records'],
                    'no_admissible_order_distinct': em['counts']['no_admissible_order_distinct'],
                    'all_orders_die_records': em['counts']['all_orders_die_records'],
                    'all_orders_die_distinct': em['counts']['all_orders_die_distinct'],
                    'required_scope_m_1_5_17': 'fully excluded: 531 = 530 composite + '
                                               '(17,827) no emitter',
                    'optional_scope_m_le_1001': 'fully excluded: 59118 = 58904 composite + 214 '
                                                'survivors, all 214 no emitter',
                    'key_survivor_17_827': {
                        'q_digits': key['q_digits'],
                        'admissible_orders': key['admissible_orders'],
                        'order7_residues_digits': [len(v) for v in key['six_order7_residues']],
                        'size_bound_digits': key['rmax_order7_digits'],
                        'conclusion': key['reason']},
                    'certificates': ['certs/Emitter856Orders.json',
                                     'certs/Emitter856Residues.json.gz',
                                     'certs/Emitter856Key17827.json'],
                    'verify': 'python -I -S -B -X int_max_str_digits=0 '
                              'Research/FlashOvernight2400/Keys3/Verify3.py  (stage A)'},
                'still_open': ['all multipliers m > 1001 (E3 external alpha=1)',
                               'internal Euler prime (q | sigma(3^856))',
                               'Euler exponent alpha >= 3'],
                'why_key_still_NON_CLOSED': (
                    'the new exclusion only removes the declared multiplier windows m <= 1001 '
                    'inside one of several disjoint domains. The canonical exact key (3,856) '
                    'also contains (i) the internal Euler case q | sigma(3^856), (ii) Euler '
                    'exponent alpha >= 3, and (iii) all multipliers m > 1001 (up to the size '
                    'bound ~10^1583 for s = 856); none of these is touched, so no complete '
                    'coverage of the key exists and shard P3_I00149 stays open.'),
                'certificate': 'Residual3856.json + certs/Emitter856*.json',
            },
        },
        'verification': {
            'new_result_entry': 'python -I -S -B -X int_max_str_digits=0 '
                                'Research/FlashOvernight2400/Keys3/Verify3.py',
            'full_replay': 'python -I -S -B -X int_max_str_digits=0 '
                           'Research/FlashOvernight2400/Keys3/Verify3.py --full',
            'full_replay_jobs': [
                'Research/DualKeyBreakthrough2400/B/36/Verify.py  (default)',
                'Research/DualKeyBreakthrough2400/G/Verify.py',
                'Research/DualKeyBreakthrough2400/G/36/Verify.py',
                'Research/AstraFinalAfternoon2400/Overnight3856/VerifyCertificate.py '
                'CertificateM1M5M17.json',
                'Research/AstraFinalAfternoon2400/Overnight3856/VerifyCertificate.py '
                'CertificateMLe1001.json'],
            'frozen_replays_done_this_session': {
                'B/36 Verify.py (default)': 'PASS; five frozen prefixes 804/1207/2450 confirmed',
                'G/Verify.py': 'PASS (residual-domain + template bounds)',
                'G/36/Verify.py': 'PASS (first-value-2 residual domain)',
                'Overnight3856 VerifyCertificate M1M5M17': 'PASS (required scope: 1 survivor)',
                'Overnight3856 VerifyCertificate MLe1001': 'PASS (all 214 Lucas n+1 proofs)',
                'High156.py': 'PASS: Kp,Kt 326438659 3791; V 3407; global high floor 2527',
                'Keys3/Verify3.py --full (2026-11-30)': 'PASS (5 min 34 s): all five frozen '
                                                        'verifiers replayed, exit 0'}},
        'boundaries': [
            'no new full key and no new closed shard; the global status is unchanged',
            'the (3,856) result is conditional on the frozen primitive-emitter theorem and the '
            'frozen tariff of Research/AstraFinalAfternoon2400/Three/Proof856.md (finite check '
            'of 5915 (s,b) windows is replayed by Verify3.py)',
            'the 215 survivor records (214 distinct primes) are prime by the frozen Lucas n+1 '
           'certificates (replayed)',
            'no probable prime is used as an exclusion; every size comparison is strict and '
            'exact; counts of different branches/layers are never added'],
        'files': {
            'Proof.md': 'proof/report (<=150 lines)',
            'Summary.json': 'this file',
            'Progress.md': 'progress log',
            'Verify3.py': 'offline stdlib verifier (exit non-zero on failure)',
            'Residual36.json': 'exact (3,6) residual domain',
            'Residual312.json': 'exact (3,12) residual domain',
            'Residual3856.json': 'exact (3,856) domain and new exclusion',
            'Emitter856Orders.py': 'builder of the (3,856) emitter-order certificates',
            'Emitter856Orders.json': 'per-survivor exclusion certificate',
            'Emitter856Residues.json.gz': 'all 131484 canonical order residues',
            'Emitter856Key17827.json': 'full detail of the required-scope survivor',
            'BuildResiduals.py': 'builder of Residual36/312/3856.json'},
    }
    (HERE / 'Summary.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')
    print('wrote Summary.json')
    print('keys:', list(summary['keys']))
    nr = summary['keys']['3,856']['new_result']
    print('(3,856):', nr['no_admissible_order_distinct'], '+', nr['all_orders_die_distinct'],
          'distinct excluded of', nr['survivors_before_distinct_primes'],
          '(records', nr['excluded_records'], '/', nr['survivors_before_records'], ')')


if __name__ == '__main__':
    main()
