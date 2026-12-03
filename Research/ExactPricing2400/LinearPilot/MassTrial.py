"""Conditional paired mass and supplier census from the accepted Q535 interval union."""
from pathlib import Path
import argparse,json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Integer535 as I;from PairedMass import run as mass

def run(k,q,parts_only=False):
    old,tasks=I.plan();d=json.loads((H/'Budget148Q535.json').read_bytes());I.need(d['Q']==str(I.Q) and d['K']==str(I.K) and [(tuple(r['key']),r['lo'],r['hi']) for r in d['tests']]==tasks and all(r['result']['excluded'] for r in d['tests']),'wrong Q535 predecessor');parts=I.partition({r['key']:r['interval'] for r in old},I.census(10**q,10**k));gaps=[(r['key'],l,h) for r in parts for l,h in r['gaps']];results=[]
    for key,l,h in gaps:
        z=I.choose((key,l,h),I.PAIR_CAP);I.need(z.get('excluded') is True and 0<=z['tested']<=z['candidates']<=I.PAIR_CAP,'unclosed gap');results.append(dict(key=key,lo=l,hi=h,result=z));print('complete',key,l,h,z['candidates'],flush=True)
    out=dict(k=k,q=q,prior=I.pin((H/'Budget148Q535.json').read_bytes().replace(b'\r\n',b'\n')),parts=parts,tests=results)
    if not parts_only:out['mass']=mass(k,q)
    return json.loads(json.dumps(out))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('k',type=int);p.add_argument('q',type=int);p.add_argument('--out',type=Path);p.add_argument('--compare',type=Path);p.add_argument('--parts-only',action='store_true');a=p.parse_args();I.need(__debug__ and bool(a.out)^bool(a.compare),'choose output or compare');z=run(a.k,a.q,a.parts_only)
    if a.compare:I.need(z==json.loads(a.compare.read_bytes()),'mismatch')
    else:
        with a.out.open('x',encoding='ascii',newline='\n') as f:json.dump(z,f,indent=1);f.write('\n')
    print('PASS',len(z['parts']),len(z['tests']),'mass' in z,flush=True)
