"""Strict paid closures under the last three x4 primary-square pairs."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X4GridPrice as G, X8Abundance as A
from X4DeepOwners import run as owner,AXES,HINTS
from X4DeepCerts import cert
from PriceMitm import small_rows


FAR=4973784075947158871391191851073740634175041972434153181


def split(B,s,t,p):
    assert cert(p) and t.d%p==0 and p not in dict(s.exact)
    for ch in G.V._split(s,t,p,B):
        a=G.V._arithmetic(ch)
        if not a.conflict and a.x*a.d<=B and a.sigma<=2*a.x:yield dict(ch.exact)[p],ch,a


def run(fixed=None):
    out=[]
    for e,f in AXES:
        if fixed is not None and f!=fixed:continue
        z=owner(e,f);sc,B,st,c,b,ban=G.branch(e,f);p=AXES[e,f];assert z['scope']==sc and z['owner']==p
        old,sm,cf,asp=G.branch,G.small_rows,G.cert,A.split
        G.small_rows,G.cert,A.split=small_rows,cert,split;res=[]
        try:
            for k in z['open']:
                s,a=G.advance(B,st,c,p,k);h=HINTS[p].get(k,())
                if k==4 and f in (6,8):h+=(FAR,);assert G.sigma(p,k)==G.prod(h)
                if f==6 and k==12:h+=(143968787,)
                if f==2 and k==4:h+=(9328282681,)
                assert G.sigma(p,k)%G.prod(h)==0 and all(cert(q) for q in h)
                G.branch=lambda _,__:(sc+[p,k],B,s,a,b|set(h),ban)
                x=G.run(e,f);assert x['scope']==sc+[p,k]
                if k==4 and f in (6,8):x['far_heights']=[i for i,_,_ in split(B,s,a,FAR)]
                res.append(dict(height=k,**x));print(e,f,k,x,flush=True,file=sys.stderr)
        finally:G.branch,G.small_rows,G.cert,A.split=old,sm,cf,asp
        out.append(dict(scope=sc,owner=p,live=z['open'],results=res,open=[r['height'] for r in res if not r['closed']]))
    return dict(scope=out[0]['scope'][:-4],branches=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('f',nargs='?',type=int,choices=(2,6,8));p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.f)
    if a.check:assert a.f is not None and z==json.loads(Path(__file__).with_name(f'X4DeepPaid{a.f}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
