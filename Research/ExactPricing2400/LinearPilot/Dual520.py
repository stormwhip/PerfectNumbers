"""Symmetric A/C supplier census with the actual separate roughness, and a 19^2 image.
The scope-only option is NOT a cutoff proof. A strict ordinary mass is a separate required input.
"""
from pathlib import Path
import sys,json,argparse
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Delta540 as D;import Integer535 as I

def census(k,q):
    K=10**k;Q=10**q;old=json.loads((H/'Budget170Q525.json').read_bytes());D.need(old['q']==525 and old['k']==170 and len(old['parts'])==15 and len(old['tests'])==11,'missing 525 predecessor');prior={tuple(t['key']):t['interval'] for t in old['parts']};parts=[]
    for ell,r,opp in ((103,D.BOTH_R,D.R),(269,D.R,D.BOTH_R)):
        # In each block the source and residual owner are >=r and another ordinary owner from the opposite block is >=opp.
        D.F.R=r;D.windows.cache_clear();rows,tr=D.refined(K*opp//r,Q,D.no_scan,ell_only=ell);D.need(not tr,'needs additional source assumption')
        for key,u in sorted(rows.items()):
            lo=r;p=prior.get(key);inh=None
            if p:
                D.need(p[0]==r,'different inherited lower endpoint');inh=(r,min(u,p[1]));lo=inh[1]+1
            parts.append(dict(key=key,span=[r,u],inherited=inh,gap=[lo,u] if lo<=u else None))
    return parts

def run(k,q):
    parts=census(k,q);res=[]
    for t in parts:
        if t['gap'] is None:continue
        ell,c,a=t['key'];l,u=t['gap'];Z=D.F.A if ell==269 else D.F.C
        if c==19:
            # Explicit equality of the full unit projection to the cyclic power test. y is a unit on the assumed blocks.
            p=19;m=p*p;units={pow(x,c,m) for x in range(1,m) if x%p};alpha=set(D.join_power.__globals__['allowed_power'](Z,c,a,p));D.need(alpha=={v for v in range(1,m) if v%p and Z*pow(v,-a,m)%m in units},'unit projection mismatch');z=D.join_power(Z,ell,a,c,l,u,p,cap=100000000)
        else:z=D.choose(((ell,c,a),l,u),100000000) if ell==269 else D.join(Z,ell,a,c,l,u,D.F.P,list_cap=16000000,cost_cap=100000000)
        D.need(z.get('excluded') is True and 0<=z['tested']<=z['candidates']<=100000000,'unresolved interval');res.append(dict(key=t['key'],interval=[l,u],result=z));print('done',t['key'],z['candidates'],z['tested'],flush=True)
    return json.loads(json.dumps(dict(k=k,q=q,prior=I.pin((H/'Budget170Q525.json').read_bytes().replace(b'\r\n',b'\n')),parts=parts,tests=res)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('k',type=int);p.add_argument('q',type=int);p.add_argument('--out',type=Path);p.add_argument('--compare',type=Path);a=p.parse_args();D.need(__debug__ and bool(a.out)^bool(a.compare),'choose output or compare');z=run(a.k,a.q)
    if a.out:
        with a.out.open('x',encoding='ascii',newline='\n') as ff:json.dump(z,ff,indent=1);ff.write('\n')
    else:D.need(json.loads(a.compare.read_bytes())==z,'scope mismatch')
    print('PASS conditional supplier scope',len(z['parts']),len(z['tests']),flush=True)
