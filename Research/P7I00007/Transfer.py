"""Transfer the verified pure ordinary 419 subtree; keep all Euler roles in its premise."""
import json, runpy, sys
from fractions import Fraction
from functools import cache
from math import prod
from pathlib import Path

H=Path(__file__).resolve().parent
R=H.parent
P=4534166740403
B=10**2400


def solve():
    assert __debug__
    history=runpy.run_path(str(R/'FlashOvernight2400/Keys7low/718/Verify718.py'))
    history['stage_factorizations']()
    forest=runpy.run_path(str(H/'Forest/Replay.py'))
    masses,opened=forest['replay']()
    assert not opened
    raw=json.loads((H/'Forest/Grown.json').read_bytes()); ch={}
    for c,p in raw['edges']:ch.setdefault(p,[]).append(c)
    reached=[419]
    for z in reached:reached.extend(ch.get(z,()))
    assert len(reached)==len(set(reached))
    rows=json.loads((R/'FlashOvernight2400/Keys7low/718/certs/Residual718.json').read_bytes())['rows']
    recomputed=runpy.run_path(str(H/'Windows.py'))['calculate']()
    result={}
    for h in (22,28,30,36,40,42,46):
        info=recomputed[str(h)]; U=Fraction(info['U_numerator'],info['U_denominator']); X=7**18*P**h
        qs={int(q) for q,n in rows[str(h)]['factors']}; additions=qs-set(reached)
        # Promote an already forced child to an unconditional root by deleting
        # its incoming edge. It is then counted once, with its own descendants.
        @cache
        def local(z):
            best=B+1; k=2
            while z**k<best:
                s=(z**(k+1)-1)//(z-1)
                if s%19:best=min(best,z**k*prod(local(c) for c in ch.get(z,()) if c not in qs and s%c==0))
                k+=2
            return best
        M=prod(local(z) if z in reached else z*z for z in qs)
        assert M>=masses[0]*prod(z*z for z in additions)
        assert min(map(int,info['windows']))>=8
        assert all(pow(z,247,P)!=1 and z<2*P**8-1 for z in set(reached)|qs)
        # Same ban, all ordinary, same edge divisibility on every actual exponent;
        # only transfer the 419 rooted half, not SAT or the h=58 remainder.
        keep={}
        for ii,exps in info['windows'].items():
            i=int(ii);a=2*P**i-1
            for e in exps:
                if X*a**e*M*P**(12*(h-1-i))*U.denominator<=B*U.numerator:
                    keep.setdefault(ii,[]).append(e)
        result[str(h)]={'M':M,'extra':sorted(additions),'windows':keep}
    return result

if __name__=='__main__':
    out=solve();path=H/'Transfer.json'
    if sys.argv[1:]==['--write']:path.write_text(json.dumps(out,indent=2)+'\n',encoding='ascii')
    else:assert not sys.argv[1:] and out==json.loads(path.read_bytes())
    for h,r in out.items():print(h,r['windows'])
