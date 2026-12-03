"""Independently replay two historical classes of monotone abundance nogoods."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from hashlib import sha256
import json
from math import gcd, isqrt, prod
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[1]
ORDER = (19, 7, 11, 31, 13, 3, 5, 17)
BUDGET = 10**2400
HEAD = 80
SINGLE = 'NightUniform/UniformClasses.json'
DOUBLE = 'NightUniform/TwoClasses.json'
MIDDAY = 'Midday/Delta.json'
CLAUDE = 'ClaudeOpus2400/OpenFrontier.json'
DIGESTS = {
    SINGLE: '923ffea49decf947509c7ab501d55ae1412aea1a186515b25c763f996ad46a84',
    DOUBLE: 'd81288c5ec6a6ada1d59dab6a4e5c14fd2c88bacc05a558cef57f51c06c773f9',
    MIDDAY: '39bf18fbe8650afa1f198f78fdcb1e5d6dbbb16c71a75f86e374b4800795a129',
    CLAUDE: '7397687d25a1b2bf480e2cc404275acda7916cf22eb5171888bf27b8036fb1d4',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def frozen(path):
    raw = (RESEARCH / path).read_bytes().replace(b'\r\n', b'\n')
    require(sha256(raw).hexdigest() == DIGESTS[path], f'frozen input drift: {path}')
    return json.loads(raw)


@cache
def odd_prime(p):
    return (type(p) is int and 3 <= p < 10**8 and p % 2 == 1
            and all(p % d for d in range(3, isqrt(p) + 1, 2)))


@cache
def sigma(p, e):
    return (p**(e + 1) - 1) // (p - 1)


@cache
def ratio(p, e):
    return Fraction(sigma(p, e), p**e)


def valuation(n, p):
    power = 0
    while n % p == 0:
        n //= p
        power += 1
    return power


def lower_bound(initial, forced, euler_free=True):
    """Use a common all-even baseline, discounted for at most one eligible Euler prime."""
    even = prod(ratio(p, c + c % 2) for p, c in forced.items())
    discount = min((ratio(p, c + (1 - c) % 4) / ratio(p, c + c % 2)
                    for p, c in forced.items() if euler_free and p % 4 == 1),
                   default=Fraction(1))
    return initial * even * min(Fraction(1), discount)


def certified_factors(rs, output, known):
    require(type(rs) is list and all(odd_prime(r) and r not in known for r in rs),
            'witness is not a distinct, external odd prime')
    require(len(rs) == len(set(rs)), 'repeated witness prime')
    forced = {r: valuation(output, r) for r in rs}
    require(all(forced.values()), 'witness does not divide certified divisor sum')
    return forced


@dataclass(frozen=True, order=True)
class Rule:
    # One or two exponent classes, plus optional support atoms. Classes are sorted.
    classes: tuple
    support: tuple = ()

    def matches(self, exact, support):
        return (all(p in exact and (exact[p] + 1) % h == 0 for p, h in self.classes)
                and all(p in support for p in self.support))

    @property
    def name(self):
        return ' & '.join([f'{p}:e+1%{h}=0' for p, h in self.classes]
                          + [f'{p}:present' for p in self.support])


def valid_class(p, h):
    return odd_prime(p) and type(h) is int and 3 <= h <= 5000 and h % 2 == 1


def replay_single(entry):
    require(type(entry) is dict and set(entry) == {'p', 'h', 'q', 'cut', 'rows'},
            'invalid support-class record')
    p, h, q, cut, evidence = (entry[k] for k in ('p', 'h', 'q', 'cut', 'rows'))
    require(valid_class(p, h) and odd_prime(q) and q != p and type(cut) is int
            and 2 <= cut <= 1000 and type(evidence) is list, 'invalid support-class atoms')
    first_output = sigma(p, h - 1)
    c = max(1, valuation(first_output, q))
    # Reconstruct every legal finite exponent and the first exponent of each monotone tail.
    domains = []
    for first, step, special in ((2, 2, False), (1, 4, True)):
        if special and q % 4 != 1:
            continue
        start = c + (first - c) % step
        end = start + step * max(0, (cut - start) // step + 1)
        domains.extend((f, f == end, special) for f in range(start, end + 1, step))
    require(len(evidence) == len(domains), 'incomplete or extra parity coverage')
    margins = []
    for row, (f, tail, special) in zip(evidence, domains):
        require(type(row) is list and len(row) == 4 and type(row[0]) is int
                and type(row[1]) is bool and type(row[2]) is bool
                and tuple(row[:3]) == (f, tail, special), 'incorrect exact or tail coverage')
        # q's divisor sum is exact only in finite rows; never export it to a tail.
        output = first_output if tail else first_output * sigma(q, f)
        forced = certified_factors(row[3], output, (p, q))
        lower = lower_bound(ratio(p, h - 1) * ratio(q, f), forced, not special)
        require(lower > 2, 'support-class lower bound is not strict')
        margins.append(lower - 2)
    return Rule(((p, h),), (q,)), len(domains), min(margins)


def replay_double(entry):
    require(type(entry) is list and len(entry) == 5, 'invalid double-class record')
    p, h, q, k, rs = entry
    require(valid_class(p, h) and valid_class(q, k) and p != q, 'invalid double-class atoms')
    output = sigma(p, h - 1) * sigma(q, k - 1)
    lower = lower_bound(ratio(p, h - 1) * ratio(q, k - 1),
                        certified_factors(rs, output, (p, q)))
    require(lower > 2, 'double-class lower bound is not strict')
    return Rule(tuple(sorted(((p, h), (q, k))))), lower - 2


def load_library():
    singles, doubles = frozen(SINGLE), frozen(DOUBLE)
    witnessed_singles = [replay_single(row) for row in singles]
    witnessed_doubles = [replay_double(row) for row in doubles]
    require(len({r for r, _, _ in witnessed_singles}) == len(singles), 'duplicate support-class row')
    # Opposite orientations are both checked (and can use different witnesses), but
    # they certify a single conjunction; never count them as two semantic rules.
    require(len({tuple(row[:4]) for row in doubles}) == len(doubles), 'duplicate oriented double-class row')
    double_rules = {r for r, _ in witnessed_doubles}
    rules = sorted({r for r, _, _ in witnessed_singles} | double_rules)
    metrics = {
        'support_class_records': len(singles),
        'support_class_finite_and_tail_witnesses': sum(n for _, n, _ in witnessed_singles),
        'double_class_records': len(doubles),
        'double_class_unique_conjunctions': len(double_rules),
        'unique_rules': len(rules),
        'support_class_minimum_excess_floor_billionths': min(x for _, _, x in witnessed_singles) * 10**9 // 1,
        'double_class_minimum_excess_floor_billionths': min(x for _, x in witnessed_doubles) * 10**9 // 1,
    }
    return rules, metrics


@cache
def odd_sigma(p, e):
    s = sigma(p, e)
    return s // (s & -s)


@cache
def context(rows):
    """Exact valid atom syntax; rebuild output and compulsory support from scratch."""
    require(rows and rows[0][0] in ORDER, 'expected a canonical root')
    require(all(odd_prime(p) and type(e) is int and e > 0 for p, e in rows), 'invalid exact row')
    exact = dict(rows)
    require(len(rows) == len(exact), 'duplicate exact prime')
    require(sum(e % 2 for e in exact.values()) <= 1
            and all(e % 2 == 0 or p % 4 == e % 4 == 1 for p, e in rows), 'illegal Euler assignment')
    output = prod(odd_sigma(p, e) for p, e in rows)
    return output, frozenset(p for p in ORDER if p in exact or output % p == 0)


SMALL = tuple(q for q in range(3, 1001, 2) if odd_prime(q))


def controls(rows):
    """Two nested arithmetic-only controls; None means retained by both."""
    output, support = context(rows)
    p = rows[0][0]
    if support.intersection(ORDER[:ORDER.index(p)]):
        return 'canonical_ban'
    for r, e in rows:
        if output % r**(e + 1) == 0:
            return 'exact_valuation_overflow'
    exact = dict(rows)
    for r in exact:
        output //= r**valuation(output, r)
    if output * prod(r**e for r, e in rows) > BUDGET:
        return 'exact_size'
    base = prod(ratio(r, e) for r, e in rows)
    if base > 2:
        return 'exact_abundance'
    small_factors = {q: valuation(output, q) for q in SMALL if output % q == 0}
    if lower_bound(base, small_factors, all(e % 2 == 0 for e in exact.values())) > 2:
        return 'small_forced_abundance'
    return None


def census(keys, rules):
    """One exact forced pivot from the library alphabet, exponent at most HEAD."""
    alphabet = {p for r in rules for p, _ in r.classes} | {p for r in rules for p in r.support}
    require(alphabet <= set(ORDER), 'application census alphabet outside canonical support')
    count, prior = Counter(), Counter()
    applications = defaultdict(list)
    strong_applications = defaultdict(list)
    for key in keys:
        o, _ = context((key,))
        for p in sorted(alphabet - {key[0]}):
            if o % p:
                continue
            for e in range(valuation(o, p), HEAD + 1):
                if e % 2 and (p % 4 != 1 or e % 4 != 1):
                    continue
                rows = key, (p, e)
                baseline = controls(rows)
                count['candidate_cells'] += 1
                if baseline:
                    prior[baseline] += 1
                if baseline and baseline != 'small_forced_abundance':
                    continue
                _, support = context(rows)
                exact = dict(rows)
                matches = [r for r in rules if r.matches(exact, support)]
                count['basic_control_survivors'] += 1
                count['basic_control_hit_cells'] += bool(matches)
                if not baseline:
                    count['strong_control_survivors'] += 1
                    count['strong_control_hit_cells'] += bool(matches)
                for rule in matches:
                    applications[(key, rule.name)].append((p, e))
                    if not baseline:
                        strong_applications[(key, rule.name)].append((p, e))
    return {
        'keys': len(keys), 'pivot_alphabet': sorted(alphabet), 'exponent_cap': HEAD,
        **{k: count[k] for k in ('candidate_cells', 'basic_control_survivors',
                                'basic_control_hit_cells', 'strong_control_survivors', 'strong_control_hit_cells')},
        'control_rejections': dict(sorted(prior.items())),
        'applications': [{'key': key, 'rule': name, 'basic_cells': cells,
                          'strong_cells': strong_applications[(key, name)]}
                         for (key, name), cells in sorted(applications.items())],
    }


def report():
    rules, metrics = load_library()
    midday = sorted({(row['root'], e) for row in frozen(MIDDAY)['remaining_shards']
                     for e in row['remaining_actuals']})
    claude = sorted(tuple(map(int, k.split(','))) for k in frozen(CLAUDE)['KeyToShards'])
    require(len(midday) == 244 and len(claude) == 42 and all(e % 2 == 0 for _, e in midday + claude),
            'unexpected historical census domains')
    return {'source_sha256_lf': DIGESTS, 'library': metrics,
            'midday': census(midday, rules), 'claude': census(claude, rules),
            'complete_fibers_claimed': 0, 'complete_keys_claimed': 0, 'shards_claimed': 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(report(), indent=2))


if __name__ == '__main__':
    main()
