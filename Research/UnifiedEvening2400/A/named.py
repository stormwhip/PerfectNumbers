"""Six compelled roots: no forest, full length scan; shared residual top-up budget DP."""
import sys,json,math
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));from verify import row,rows,S,val
from extra_forest import prime
BASES=(3,11,2677,629311,12328051,371183958661)
def calc():
    tar,H,X,L,D,cap=row(*rows[2]);B=10**2400;A=math.prod(S(q,k) for q,k in zip(tar,H));state={(0,0):1};info={}
    for p in BASES:
        assert prime(p);c=val(D,p);assert c>0
        # For each supply and Euler flag store least required contribution to actual N/L.
        opts={};cands={};h=c
        while L*p**(h-c)<=B:
            if h%2==0 or p%4==h%4==1:
                u=S(p,h);o=u//(1+(h%2));v=tuple(val(o,q) for q in tar);free=o//math.prod(q**a for q,a in zip(tar,v));cost=p**(h-c)
                if all(b<=k for b,k in zip(v,cap)) and L*cost*free<=B and A*u<=2*X*p**h:
                    assert not any(v[1:]),(p,h,v);key=(v[0],h%2);opts[key]=min(opts.get(key,B+1),cost);cands.setdefault(key,[]).append(h)
            h+=1
        info[p]=[[a,e,min(v),max(v),len(v)] for (a,e),v in sorted(cands.items())];new={}
        for (a,e),u in state.items():
            for (b,f),v in opts.items():
                if e+f>1 or L*u*v>B:continue
                k=(a+b,e+f);new[k]=min(new.get(k,B+1),u*v)
        state=new
    return dict(local=info,max_named=max(a for a,e in state),states=[(a,e) for a,e in sorted(state)])
if __name__=='__main__':print(json.dumps(calc(),indent=2))
