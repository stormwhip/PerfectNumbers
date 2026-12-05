"""Check the simultaneous two-owner square grid left by X4Local."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Local import P,Q,FIXED,OUTPUT,T,problem,registry,split,classes,run as local


def run():
    z=local();p,_,B,st,a=problem(4);_,st,a=next(v for v in split(B,st,a,p) if v[0]==2)
    ax=z['axes'];A=ax[str(P)]['open'];C=ax[str(Q)]['open'];bans=set(z['bans'])
    bank=set(FIXED[4])|set(OUTPUT[4][2])|set(T.O.primes(3000)); out=[]
    for e in A:
        _,ch,c=next(v for v in split(B,st,a,P) if v[0]==e)
        assert c.d%Q==0 and registry()(Q)
        rows={f:(dh,d) for f,dh,d in split(B,ch,c,Q)}
        for f in C:
            if f not in rows:out.append(dict(heights=[e,f],closed=True,no_legal_joint_state=True));continue
            dh,d=rows[f];n=tuple(sorted(q for q in bank if d.d%q==0));assert all(registry()(q) for q in n)
            opts=classes(B,dh,d,n,bans)
            prices=[]
            for u,(_,xs) in opts.items():
                v=d.x*d.d*prod(q**(X[0]-T.R.C.valuation(d.d,q)) for q,X in xs.items());prices.append((u,v))
            out.append(dict(heights=[e,f],closed=all(v>B for u,v in prices),
                            minima=[[u,len(str(v))-1] for u,v in prices]))
    return dict(scope=z['scope'],axes=[P,Q],bans=z['bans'],shape=[len(A),len(C)],results=out,open=[v['heights'] for v in out if not v['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4GridReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
