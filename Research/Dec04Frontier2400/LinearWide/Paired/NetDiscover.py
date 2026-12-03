"""Optional SymPy hint discovery for exact NetBudget proofs (never a verifier)."""
import argparse
import json
import sys
from pathlib import Path
from itertools import chain
from math import gcd
sys.path.insert(0,str(Path(__file__).resolve().parent))
from NetBudget import HERE,run,certified,sig,hints,valuation
from sympy import factorint

def main():
    p=argparse.ArgumentParser();p.add_argument('K',type=int);p.add_argument('--flow',nargs=2,type=int);p.add_argument('--limit',type=int,default=150000);p.add_argument('--rounds',type=int,default=25);p.add_argument('--packet',default='NetHints.json');p.add_argument('--prior',type=int);a=p.parse_args()
    path=HERE/a.packet
    if path.name!='NetHints.json':raise ValueError('one discovery writer only')
    history={(r,h):set(ps) for r,h,ps in json.loads(path.read_bytes())} if path.exists() else {}
    for n in range(a.rounds):
        try:
            print('PASS',run(a.K,near=a.flow is not None,euler_flow=tuple(a.flow or (0,0)),prior=a.prior),flush=True);return
        except ArithmeticError as err:
            data=err.args[0]
            if not isinstance(data,tuple) or data[0] not in ('sieve sentinel','open'):raise
            known=data[2];print('REFUSAL',known,flush=True)
        old=hints();changed=0
        for r,h in known.items():
            if h==1:continue
            value=sig(r,h)
            # Discovery may leave a composite (or a genuine uncertified larger prime).
            # Only machine-verified primes are stored. The proof checks again.
            for t in factorint(value,limit=a.limit):
                t=int(t)
                if t<150001 or not certified(t) or t in old.get((r,h),()):continue
                if value%t:raise ValueError('wrong discovery factor')
                history.setdefault((r,h),set()).add(t);changed+=1
        if not changed:raise ValueError('no new certified factor at',known)
        text=json.dumps([[r,h,sorted(ps)]for (r,h),ps in sorted(history.items())],indent=1)+'\n'
        # One writer owns this optional packet; discovery cannot update a proof result.
        path.write_text(text,encoding='ascii',newline='\n');print('HINTS',changed,flush=True)
    raise ValueError('round limit is not proof')

if __name__=='__main__':main()
