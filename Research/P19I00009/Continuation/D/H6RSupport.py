"""Exact-support pass of the unresolved P²/R axis; no numerical factor hints accepted."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H6P2R2 import P,R,Scope,prime,init,scope,sigma,hints_for
from LowF18 import exponents,support

PART={4:(11,31,41),6:(38061371237,),8:(37,541,34651,63541),10:(23,),12:(12377,127453,104287),14:(11,31,41,61,181,4561,8311,11313301,14243701),16:(103,307,51749,168986869)}

def run(es):
    init(); rows=scope(6)|{P:2};assert prime(R) and sigma(P,2)%R==0
    n,tail,a=exponents(rows,R,auth=prime);assert (n,tail,a)==(1,51,list(range(2,25,2)))
    assert set(es)<=set(PART) and len(es)==len(set(es))
    h=tuple(Scope.factors(6))+hints_for(2);key=[18,6,P,2];z=[]
    for e in es:
        f=PART[e];assert all(prime(q) and sigma(R,e)%q==0 for q in f)
        v=support(rows|{R:e},h+f,auth=prime)
        z.append(dict(scope=key+[R,e],closed=v['closed'],support=v))
        print(json.dumps(z[-1],sort_keys=True),file=sys.stderr,flush=True)
    return dict(scope=key,owner=R,checked=es,cuts=[u['scope'][-1] for u in z if u['closed']],results=z)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',nargs='+',type=int);p.add_argument('--check',action='store_true');a=p.parse_args()
    z=run(a.e)
    if a.check:
        assert a.e==z['cuts']==[14]
        assert z==json.loads((HERE/'H6R14Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
