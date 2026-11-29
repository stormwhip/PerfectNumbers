"""Simultaneous four-target classes: certify complete per-block row maxima."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SquarePairs import P,H,CAP,roots,prod,product,divisors

def run():
    rows=[roots(p,k) for p,k in zip(P,CAP)]; rr=[]
    for z,h in zip(P,H):
        n=(z**(h+1)-1)//(z-1)
        for p in P:
            while n%p==0: n//=p
        maxsmall=1; frontier=tables=0; hits=set()
        for js in product(*(range(k+1) for k in CAP[1:])):
            js=(0,)+js; m=prod(rows[k][e][0] for k,e in enumerate(js)); i=0
            while m**3<=n:
                maxsmall=max(maxsmall,m)
                if i==CAP[0]: break
                i+=1; m*=19
            if m**3<=n:continue
            js=(i,)+js[1:]
            if any(e and (m//p)**3>n for p,e in zip(P,js)):continue
            frontier+=1; s=1; rs=[0]
            for k,e in enumerate(js):
                v,ys=rows[k][e]; inv=pow(s,-1,v)
                rs=[x+s*((y-x)*inv%v) for x,y in product(rs,ys)];s*=v
            assert m==s
            for r in rs: hits.update(divisors(n,s,r));tables+=1
        assert not hits,hits
        rr.append(dict(source=z,frontier=frontier,tables=tables,hits=sorted(hits),J_upper=maxsmall))
    assert max(d['J_upper'] for d in rr)**4<10**374
    return rr
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
