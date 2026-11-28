"""Assemble certificate.json from the discovery results (generation only, fast).

Inputs (all produced by discovery scripts in this directory):
  joint_price_1211.json  -- weighted-price grid (weights (1,2,1,1)) over (v_A6, v_D)
  q12_levels_dump.json   -- 222 necessary q^12 (a,j) levels with out/inside flags
The acceptance verifier re-derives every fact; nothing here is trusted by it.
"""
import sys, json, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from verify_certificate import (Q, A6, A10, D, B, BOOK_SHA, dom, small_factors, phi_q,
                                primes_upto, load_book)

def main():
    book = load_book()
    L6, ov6 = dom(6, A6)
    L10, ov10 = dom(10, A10)
    LD, ovD = dom(6, D)
    ps = primes_upto(10**6)
    F6 = small_factors(phi_q(6), ps)
    F10 = small_factors(phi_q(10), ps)
    F12 = small_factors(phi_q(12), ps)
    assert F6 == [(43,1),(71,1)] and F10 == [(23,1)] and F12 == []

    grid = json.load(open(HERE/'joint_price_1211.json'))
    assert grid['weights'] == [1,2,1,1]
    joint = []
    for k, v in grid['results'].items():
        f, g = map(int, k.split(','))
        assert f % 2 == 0 and g % 2 == 0 and 2 <= f <= 28 and 2 <= g <= 34
        if v['excluded']:
            joint.append({'f': f, 'g': g, 'weights': [1,2,1,1]})
    joint.sort(key=lambda r: (r['f'], r['g']))
    assert len(joint) == 81, len(joint)

    lv = json.load(open(HERE/'q12_levels_dump.json'))
    pairs = sorted([[r['a'], r['j']] for r in lv])
    assert len(pairs) == 222
    assert sum(1 for r in lv if r['out']) == 81

    cert = {
        'schema': 'opn-root19-46-triage-cert',
        'version': 1,
        'statement': (
            'Triage certificate for the exact key (19,46) (canonical root 19, v_19(N)=46, '
            '19^46 || N, N odd perfect <= 10^2400). q = sigma(19^46) is prime; the exact-q '
            'fibers 6, 10, 12 remain open. New rigorous increments: (a) forced small prime '
            'factors 43,71 of sigma(q^6) and 23 of sigma(q^10), and roughness of sigma(q^12) '
            '(no prime factor <= 10^6); (b) strict weighted-price exclusion of 81 of the 238 '
            'even (v_A6,v_D) pairs in the q^6 fiber. Does NOT close the key or any shard, and '
            'does not shrink the published projections 2..28 / 2..34 / 2..20.'
        ),
        'inputs': {
            'q': str(Q), 'A6': str(A6), 'A10': str(A10), 'D': str(D),
            'book': 'Research/Night2400/C11/DeepLeaves.json.gz', 'book_sha256': BOOK_SHA,
            'book_keys': [str(Q), str(A6)],
        },
        'domains': {'A6': L6, 'A10': L10, 'D': LD,
                    'first_overflow': {'A6': ov6, 'A10': ov10, 'D': ovD}},
        'proof46_excluded': {'A6': list(range(30, 39, 2)), 'A10': list(range(22, 37, 2)),
                             'weights_q6': [2, 4, 2], 'weights_q10': [2, 4, 2]},
        'forced': {
            'small_factors_sigma_q6': [[p, e] for p, e in F6],
            'small_factors_sigma_q10': [[p, e] for p, e in F10],
            'small_factors_sigma_q12': [[p, e] for p, e in F12],
            'trial_division_bound': 10**6,
            'consequences': ['43^2 | N', '71^2 | N', '23^2 | N',
                             'every prime factor of C = sigma(q^12) exceeds 10^6'],
        },
        'q12_levels': {'raw': 564, 'price_failers': 289, 'source_failers': 53, 'necessary': 222,
                       'outside_possible': 81, 'no_outside': 141, 'pairs': pairs},
        'joint_exclusions': joint,
        'counts': {'domains': {'A6': len(L6), 'A10': len(L10), 'D': len(LD)},
                   'joint_pairs_total': 238, 'joint_excluded': len(joint),
                   'joint_remaining': 238 - len(joint), 'q12_necessary_pairs': len(pairs)},
        'scope': ('Conditional on q = sigma(19^46) and N <= 10^2400, 19^46 || N. No new large '
                  'factorization, no GRH, no squarefreeness assumption. Does not close (19,46).'),
    }
    raw = json.dumps(cert, indent=1) + '\n'
    open(HERE/'certificate.json', 'w').write(raw)
    print('wrote certificate.json', len(raw), 'bytes sha256',
          hashlib.sha256(raw.encode()).hexdigest())

if __name__ == '__main__':
    main()
