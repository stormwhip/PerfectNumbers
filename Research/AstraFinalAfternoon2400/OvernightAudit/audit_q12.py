"""Audit stage 3: q^12 level set with the independent price and balance formula."""
import sys, json, time, math
from pathlib import Path
from math import gcd, prod
sys.set_int_max_str_digits(0)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit_price import weighted_price, B, sigma
from audit_core import balance_lower

Q = 70169234660105574400577005075855017842743056666917902427141


def main():
    t0 = time.time()
    V, Qv, caps, E = weighted_price([(19, 46), (Q, 12)], [2, 4])
    X = 19**46 * Q**12
    Sq = Q * sigma(Q, 12)
    C = Sq // gcd(Sq, X)
    blocks = [Q // gcd(Q, X), sigma(Q, 12) // gcd(sigma(Q, 12), X)]
    assert prod(blocks) == C
    print('q12 price: V>B', V > B, 'E entries', len(E), 'caps', caps, flush=True)
    price_fail = size_fail = ext_fail = source_fail = remain = outside = no_out = interior = 0
    pairs = []
    slack = []
    for a in range(caps[0] + 1):
        for j in range(caps[1] + 1):
            m = 19**a * Q**j
            lo = 2 * m - 1
            k = 19**(2 * a) * Q**(4 * j)
            top = B * k // V
            if lo > top:
                price_fail += 1
                continue
            if X * C * lo > B and all(bl < lo for bl in blocks):
                size_fail += 1
                continue
            if any(bl >= lo for bl in blocks):
                interior += 1
            if X * C * lo > B:
                ext_fail += 1
                continue
            minmass = (2 * lo + 2) // 3
            o = (X * C * lo * minmass <= B)
            low = balance_lower(Q, 13, j, lo, 12)
            ins = (X * C * lo * max(1, low) <= B)
            if not o and not ins:
                source_fail += 1
                continue
            remain += 1
            pairs.append([a, j])
            if o:
                outside += 1
            else:
                no_out += 1
                if low > 1:
                    slack.append((a, j, B / (X * C * lo * low)))
    assert (price_fail, size_fail, ext_fail, source_fail, remain) == (289, 0, 0, 53, 222), \
        (price_fail, size_fail, ext_fail, source_fail, remain)
    assert (outside, no_out) == (81, 141), (outside, no_out)

    def log10(fr):
        return (fr.numerator.bit_length() - fr.denominator.bit_length()) * math.log10(2)
    ratios = [r for _, _, r in slack]
    small = [[a, j] for a, j, r in slack if r < 10**6]
    out = {'V_gt_B': bool(V > B), 'E': len(E), 'caps': list(caps),
           'price_fail': price_fail, 'source_fail': source_fail, 'necessary': remain,
           'outside': outside, 'no_out': no_out, 'interior_vectors': interior,
           'pairs': sorted(pairs),
           'slack': {'n': len(ratios), 'min_log10': round(log10(min(ratios)), 3),
                     'max_log10': round(log10(max(ratios)), 3), 'below_1e6': small},
           'seconds': round(time.time() - t0, 1)}
    json.dump(out, open(HERE / 'q12_audit.json', 'w'), indent=0)
    print('PASS stage3: 564 -> %d price / %d source / %d necessary; %d outside / %d inside; '
          'interior-window vectors %d; slack 10^%.2f..10^%.2f; <1e6: %s; %.1fs'
          % (price_fail, source_fail, remain, outside, no_out, interior,
             out['slack']['min_log10'], out['slack']['max_log10'], small, out['seconds']))


if __name__ == '__main__':
    main()
