"""Exact anchor-2/x8 primary sextic compulsory owner and output bans."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import problem,split,sigma,registry,T,FIXED
from X8Abundance import classes,ratio
from X4OcticGrid import price

Q=3389


def run():
    p,_,B,st,a=problem(8);_,st,c=next(v for v in split(B,st,a,p) if v[0]==6)
    assert c.d%Q==0 and registry()(Q) and sigma(p,6)%Q==0
    assert c.d%27==0 and all(c.d%q==0 for q in (13,43))
    import H6LocalBans
    assert H6LocalBans.run()['whole_h6_forbids']==5
    b=set(FIXED[8])|{29,617,Q}|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0))
    t=classes(B,st,c,n,{5,7});assert t and 11 not in n and 11 not in dict(st.exact)
    assert all(v*ratio(11,2)>2 for v,_ in t.values())
    ban={5,7,11};out=[]
    for e,ch,a in split(B,st,c,Q):out.append(dict(height=e,**price(B,ch,a,b,ban)))
    return dict(scope=[2,6,2,719850697,8,p,6],owner=Q,bans=sorted(ban),results=out,open=[z['height'] for z in out if not z['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8PrimarySexticReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
