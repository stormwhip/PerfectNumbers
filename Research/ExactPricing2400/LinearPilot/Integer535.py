"""Split the two large residue joins into bounded disjoint subintervals at Q=10**535.
Use the corrected Q536 proof as a prerequisite; no coordinate deduction belongs to this file.
"""
import argparse,itertools,json,subprocess,sys,tempfile
from pathlib import Path
from math import prod,isqrt
from time import perf_counter
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from Delta540 import F,R,census,partition,choose,need
from Stream536Verify import X,Y,EXTRA,alphabet,packet,controls,frozen_scope,PAIR_CAP
from Integer536 import CPP_SHA,FLAGS,pin
from OwnerProfile148 import baseline,EXTRA as MEXTRA,hint,BOTH_R,P,S,D,certified,sig,verify
from Delta539 import pinned_json
Q=10**535;K=10**148;BASE='49dcd572dd52406d0d40c1c6d167ddfc4de7b08c65e5e4f46db270381caa0900'

def mass():
    hints,_=baseline(Q)
    for row,ps in MEXTRA.items():
        need(all(certified(t) and t<Q and D%t and sig(*row)%t==0 for t in ps),'bad original owner hint')
        hints[row]=sorted(set(hints.get(row,()))|set(ps))
    r,e,t=hint();need(t<Q and D%t and sig(r,e)%t==0 and certified(t),'new cutoff hint')
    hints[r,e]=sorted(set(hints.get((r,e),()))|{t});sat=sorted({p for ps in hints.values() for p in ps if p>=BOTH_R});need(len(sat)==27,'wrong satellite count')
    return verify(K,extras=hints,eu_min=Q,owner_cap=BOTH_R-1,block_roughness=BOTH_R,satellites=sat,distinct_free=True)

def plan():
    d=pinned_json('Budget148Q536Corrected.json',BASE);prev,gaps=frozen_scope()
    need([(tuple(t['key']),*t['interval']) for t in d['tests']]==gaps and all(t['result']['excluded'] for t in d['tests']) and d['total_candidates']==83558031,'bad predecessor cuts')
    old={r['key']:r['interval'] for r in prev};parts=partition(old,census(Q,K));return parts,[(r['key'],lo,hi) for r in parts for lo,hi in r['gaps']]

def filters(c):
    if c==7:return tuple(tuple((p,alphabet(p)) for p in group) for group in (X,Y,EXTRA))
    # 11th-power image for the y orientation of A=r^11*y. The unit
    # alphabet modulo 121 is derived directly, not from a cyclicity guess.
    need(c==11,'unexpected streamed power')
    groups=((538,121,89,331,397,463),(23,67,199,353,419,617),(661,683,727,859,881,947,991,1013,1123,1277))
    def alpha(p):
        if p==538:return [1]
        if p==121:return sorted({F.A*pow(pow(r,11,p),-1,p)%p for r in range(1,p) if r%11})
        need(p%11==1 and all(p%i for i in range(2,isqrt(p)+1)) and F.A%p,'nonunit prime')
        return [u for u in range(1,p) if pow(F.A*pow(u,-1,p)%p,(p-1)//11,p)==1]
    return tuple(tuple((p,alpha(p)) for p in group) for group in groups)

def native(exe,c,lo,hi):
    groups=filters(c);data=packet(lo,hi,*groups,PAIR_CAP,65536)
    rr=subprocess.run([str(exe),'--full'],input=data,text=True,check=True,capture_output=True,timeout=1200).stdout.splitlines();t=rr.pop().split();need(len(t)==8 and t[0]=='COMPLETE','truncated enumeration')
    primary,n,visits,win,xn,yn,slots=map(int,t[1:]);need(visits==prod(len(v) for _,v in groups[0]) and 0<=n==len(rr)<=primary<=PAIR_CAP and slots<=20000000,'native tally')
    seen=set()
    for row in rr:
        tag,x=row.split();x=int(x);need(tag=='N' and lo<=x<=hi and x not in seen and all(x%p in v for gr in groups for p,v in gr),'invalid exact emission');seen.add(x)
        co,rem=divmod(F.A,x);need(rem or F.root(co,c)**c!=co,'potential factorization remains')
    return dict(lo=lo,hi=hi,pairs=primary,emissions=sorted(seen),visits=visits,windows=win)

def run(exe):
    parts,gaps=plan();print('inventory',len(parts),len(gaps),flush=True);met=mass();print('mass',met,flush=True);result=[]
    for key,lo,hi in gaps:
        if key in [(269,7,1),(269,11,1)]:
            group=filters(key[1]);density=prod(len(v) for gr in group[:2] for _,v in gr);mod=prod(p for gr in group[:2] for p,_ in gr);width=80_000_000*mod//density;rs=[]
            for l in range(lo,hi+1,width):rs.append(native(exe,key[1],l,min(l+width-1,hi)));print('tile',key,rs[-1]['pairs'],flush=True)
            need(rs and rs[0]['lo']==lo and rs[-1]['hi']==hi and all(a['hi']+1==b['lo'] for a,b in zip(rs,rs[1:])),'tile partition');z=dict(excluded=True,tiles=rs)
        else:
            z=choose((key,lo,hi),PAIR_CAP);need(z.get('excluded') is True and 0<=z['tested']<=z['candidates']<=PAIR_CAP,'unresolved aux gap')
        result.append(dict(key=key,lo=lo,hi=hi,result=z));print('complete gap',key,flush=True)
    return dict(Q=str(Q),K=str(K),predecessor=BASE,mass=met,parts=parts,tests=result)

if __name__=='__main__':
    need(__debug__,'assertions required');p=argparse.ArgumentParser();p.add_argument('--compare',type=Path);p.add_argument('--out',type=Path);a=p.parse_args();need(bool(a.compare)^bool(a.out),'choose output or cold compare')
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'join.exe';cpp=H/'Stream536.cpp';need(pin(cpp.read_bytes().replace(b'\r\n',b'\n'))==CPP_SHA,'native source drift');subprocess.run(['g++',*FLAGS,str(cpp),'-o',str(exe)],check=True);controls(exe);z=json.loads(json.dumps(run(exe)))
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'full receipt mismatch')
    else:
        with a.out.open('x',encoding='ascii',newline='\n') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']))
