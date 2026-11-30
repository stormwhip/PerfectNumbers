"""Re-evaluate 19:46 q^6 descendants with V's optional-Euler forest; archived C cert backend only."""
import sys,json
from pathlib import Path
from math import prod
from ForestCheck import lower,strip
from FifthCheck import sig
H=Path(__file__).resolve().parent.parent/'C/Phase2';sys.path.insert(0,str(H));import Other46 as c

def main():
    vs,edges,cert=c.extras();win=json.loads((H/'Other46.json').read_bytes());dom=c.dom46();assert len(dom)==157 and len(win)==157 and len({k for k,v in win.items() if v[0]!='open'})==101
    for f,g in dom:
        if win[f'{f},{g}'][0]=='open':continue
        rows=[(19,46),(c.q,6),(c.g0,f),(c.D,g)];x=prod(p**a for p,a in rows);y=prod(sig(p,a) for p,a in rows);d=strip(y,prod(dict(rows)))
        if x*d>10**2400 or y>2*x or any(y%p**(a+1)==0 for p,a in rows):continue
        # Build untrusted donor in deterministic BFS; this graph has many suggested parents.
        ban=set(dict(rows));roots=sorted(p for p in vs if p not in ban and d%p==0);seen=set(roots);q=roots[:];adj={};ee=[]
        for t,s in edges:
            if t not in ban and s not in ban:adj.setdefault(s,[]).append(t)
        for s in q:
            for t in adj.get(s,[]):
                if t not in seen:seen.add(t);q.append(t);ee.append((t,s))
        val=lower(rows,[],dict(roots=roots,owners=ee,head=32),bad=(),checker=cert);assert val>10**2400;print(f,g,len(str(val))-1,flush=True)
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);main()
