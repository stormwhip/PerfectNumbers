"""Generate deterministic full positive true-return exponent-five outer census."""
from collections import Counter
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Caps import P,S,T,ROUGH,admissible_classes,n,need,valuation


def census(min_total=1):
    if not __debug__:raise ValueError('assertions required by historical bank')
    _,classes=admissible_classes()
    need(all(b<2**64 for ps in classes.values() for _,_,b in ps),'window outside deterministic primality range')
    checked=[]
    for c,ps in sorted(classes.items()):
        if sum(c)<min_total:continue
        for a,d,b in ps:
            for q in range(a,b+1,d):
                if gcd(q*(q+1),n.BANS*P*S)!=1:continue
                z=n.sig(q)
                if gcd(z,n.BANS)!=1:continue
                if (valuation(z,P),valuation(z,S))!=c or not n.prime(q):continue
                if q>=ROUGH and gcd(q,n.D)!=1:continue
                checked.append((q,*c))
    need(len(checked)==len({q for q,_,_ in checked}),'duplicate exterior base')
    return sorted(checked)


if __name__=='__main__':
    q=census(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    print('candidates',len(q),'cap',max(x[0] for x in q),'class counts',sorted(Counter((i,j) for _,i,j in q).items()))
