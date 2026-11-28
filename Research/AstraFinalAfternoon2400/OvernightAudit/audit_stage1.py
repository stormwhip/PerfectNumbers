"""Audit stage 1 (fast): q primality, A6/A10/D, direct domains, forced small primes."""
import sys, json, gzip, hashlib, time
from pathlib import Path
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit_core import (Q, A6, A10, D, BOOK, BOOK_SHA, prove, prime64, primes_upto,
                        small_factors, phi, direct_domain, sigma, B)

def main():
    t0 = time.time()
    b = BOOK.read_bytes()
    assert hashlib.sha256(b).hexdigest() == BOOK_SHA
    book = json.loads(gzip.decompress(b))['ecpp']
    assert (19**47 - 1) // 18 == Q and sigma(19, 46) == Q
    out = {'q': {'prime': prove(Q, book), 'mod4': Q % 4, 'chain_rows': len(book[str(Q)])}}
    assert Q % 4 == 1
    out['A6'] = {'prime': prove(A6, book), 'mod4': A6 % 4,
                 'divides': sigma(Q, 6) % A6 == 0}
    out['A10'] = {'prime': prove(A10, book), 'mod4': A10 % 4,
                  'divides': sigma(Q, 10) % A10 == 0}
    out['D'] = {'prime': prove(D, book), 'mod4': D % 4, 'divides': sigma(Q, 6) % D == 0}
    assert all(out[k]['divides'] for k in ('A6', 'A10', 'D'))
    L6, ov6 = direct_domain(6, A6)
    L10, ov10 = direct_domain(10, A10)
    LD, ovD = direct_domain(6, D)
    assert L6 == list(range(2, 39, 2)) and ov6 == 78
    assert L10 == list(range(2, 37, 2)) and ov10 == 76
    assert len(LD) == 41 and ovD == 110
    out['domains'] = {'A6': L6, 'A10': L10, 'D': LD,
                      'overflow': {'A6': ov6, 'A10': ov10, 'D': ovD}}
    ps = primes_upto(10**6)
    F6, F10, F12 = small_factors(phi(6), ps), small_factors(phi(10), ps), small_factors(phi(12), ps)
    assert F6 == [(43, 1), (71, 1)] and F10 == [(23, 1)] and F12 == []
    assert sigma(Q, 6) % 43 == 0 and sigma(Q, 6) % 71 == 0 and sigma(Q, 10) % 23 == 0
    out['forced'] = {'sigma_q6': F6, 'sigma_q10': F10, 'sigma_q12': F12}
    out['seconds'] = round(time.time() - t0, 2)
    json.dump(out, open(HERE / 'audit_stage1.json', 'w'), indent=0)
    print('PASS stage1: q prime (ECPP), residues; domains 19/18/41 values with overflows '
          '78/76/110; forced primes 43,71 / 23 / none; %.1fs' % out['seconds'])

if __name__ == '__main__':
    main()
