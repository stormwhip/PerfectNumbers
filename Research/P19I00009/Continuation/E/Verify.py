"""Replay only the E scoped h1 local receipts; no original cell closure."""
from pathlib import Path
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H1CarrierTail
import H1DominantSquare
import H1Five
import H1FiveNear


def check(m):
    data=m.run()
    assert data==json.loads((HERE/(m.__name__+'Receipt.json')).read_bytes())
    return data


if __name__=='__main__':
    assert __debug__
    p=check(H1Five)
    n=check(H1FiveNear)
    z=check(H1CarrierTail)
    t=check(H1DominantSquare)
    assert p['scope']==n['scope']==z['scope']==t['scope']==[18,1,0]
    assert len(p['open'])==n['prior']==342 and n['remaining']==329
    assert z['exact_tail_t_return']==8 and t['exact_excluded_j']==list(range(13,18))
    print('h1/v3=0: exact local five-height cover 329; common-carrier T-return cap 8; square T-return cap 12. No original cell closure.')
