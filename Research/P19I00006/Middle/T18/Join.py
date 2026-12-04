"""Cold coordinator for whole-f coverage of the t=18 fiber.

Whole-f integrations are explicit. Merely adding a partial packet beneath
Low, Low4, or High never changes this receipt.
"""
import json
from pathlib import Path
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from ReplayForests import verify_join_base


def verify():
    assert __debug__
    base=verify_join_base()
    live=set(base['closed_exact_satellite_union'])|set(base['remaining_exact_satellite'])
    covered=set(base['closed_exact_satellite_union'])
    assert len(live)==66 and len(covered)==61 and live-covered=={1,2,4,22,30}
    # Future adapters belong here. Each must independently prove its entire
    # f-scoped exact exponent domain (not merely finish some descendants).
    # No optional partial packet is accepted as whole-f evidence here.
    remaining=sorted(live-covered)
    return {**base,'status':'OPEN' if remaining else 'PROVED',
            'whole_t_fiber_closed':not remaining,'arithmetic_live_exact_satellites':sorted(live),
            'closed_exact_satellite_union':sorted(covered),'remaining_exact_satellite':remaining}


if __name__=='__main__':
    receipt=verify()
    print(json.dumps(receipt),flush=True)
