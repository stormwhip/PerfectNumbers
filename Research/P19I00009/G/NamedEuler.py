"""Measure the named linear Euler branch in the actual f12 original-second certificates.

Stock ManyTargets reports two bounds, both of which must be strict. Its
worst branch includes named Euler entries at height 1, not only h >= 5.
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Rebuild import B, N, arithmetic, sigma, vp
sys.path.insert(0, str(N/'LeadCells'))
import JointSplits as J
import ManyTargets as M


def run():
    assert __debug__
    orig = M.cost
    stats = {}

    def audited(rows, targets, hints):
        raw, worst, ordinary, _, gaps = orig(rows, targets, hints, details=True)
        x,out,D,live = arithmetic(tuple(sorted(rows.items())))
        assert live and all(g==rows[p]-vp(out,p) > 0 for p,g in zip(targets,gaps))
        # If a named q is chosen as Euler with h=1, the ordinary term is
        # replaced by q/M(q)^2. This candidate is in special[q].
        if not any(e%2 for e in rows.values()):
            for q,cost in ordinary.items():
                if q%4 != 1 or vp(D,q) != 1:
                    continue
                assert any(sigma(p,e)%q == 0 for p,e in rows.items())
                one = M.ratio(q,1,targets,gaps,rows,out)
                if one is None:
                    continue
                stats['eligible_named_linear'] += 1
                stats['largest_rebate_floor'] = max(stats['largest_rebate_floor'], len(str((cost/one).numerator//(cost/one).denominator))-1)
                assert worst >= cost / one
                assert raw/worst <= raw/cost*one
        result = orig(rows, targets, hints)
        assert result and min(result[:2]) > B
        if any(e%2 for e in rows.values()):
            assert result[0] == result[1] == raw
        else:
            assert result[0] == raw/worst
        stats['price_leaves'] += 1
        return result

    M.cost = audited
    try:
        for path in sorted((N/'LeadCells/JointSplits').glob('F*.json')):
            stats = dict(eligible_named_linear=0, largest_rebate_floor=-1, price_leaves=0)
            result = J.run(path)
            print(json.dumps({**result, **stats}), flush=True)
    finally:
        M.cost = orig


if __name__ == '__main__':
    run()
