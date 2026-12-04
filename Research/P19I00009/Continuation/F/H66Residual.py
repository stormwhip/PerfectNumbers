"""Scoped h66 final residual: exact free-emitter input CRT and full carrier windows."""
import argparse,json
from bisect import bisect_right
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
from math import gcd,lcm,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66P2Last import projection,C
from LargeOrder import lift
from PairedPrice import root,possible

HERE=Path(__file__).resolve().parent


def ceil(a,b):return -(-a//b)


@cache
def options(p,j,room,floor):
    """Exact possible orders for a positive valuation j, or no condition."""
    m=p**j
    assert j>0 and p>room.bit_length()+1
    ans=[]
    for d in range(3,room.bit_length()+2,2):
        if (p-1)%d or floor**(d-1)>room:continue
        hi=root(room,d-1)
        rr=tuple(sorted(r for r in lift(p,d,j) if r<=hi))
        if rr:ans.append((d,m,rr))
    return tuple(ans)


def free_projection(data,windows,*,trial_limit=120000,floor=3):
    """Only exact exclusions are counted; every exhausted budget stays open."""
    X,D,U=data['X'],data['D'],data['qcap'];pw=data['pw'];ts=data['ts'];stat=Counter();open_=[]
    # All unpaid small primes were deducted as named owners. But an ordinary
    # prime outside unpaid demand can still be small, so do not presuppose a
    # roughness lower bound for a genuinely free emitter.
    assert floor==3
    # Safe merge: for equal full return, drop all q coordinate information and
    # weaken to smallest q_min. One proof then prices all originating boxes.
    low={}
    for ids,other,start,stop,q0,qhi in windows:
        assert q0<=qhi
        for j in range(start,stop):
            v=(other[0],j,*other[1:]);assert len(v)==len(ts)
            low[v]=min(q0,low.get(v,q0))
    stat['returns']=len(low)
    for vec,q0 in sorted(low.items()):
        H=prod(g[j] for g,j in zip(pw,vec));W=U//q0
        target=2*q0*H//3
        if W<=target:stat['input_cut']+=1;continue
        active=tuple((p,j) for p,j in zip(ts,vec) if j)
        opts=[options(p,j,W,3) for p,j in active]
        if not active:open_.append((vec,'zero'));continue
        for shape in product(*opts):
            # With each order d, true h+1 is an odd multiple of their lcm.
            order=lcm(*(d for d,_,_ in shape))
            for u in range(order,W.bit_length()+2,2*order):
                e=u-1
                if 3**e>W:break
                lo=max(3,root(target,e)+1);hi=root(W,e)
                if hi<lo:continue
                qq=[(bisect_right(rr,hi),m,rr) for _,m,rr in shape]
                parts=[(0,1)]
                for n,m,rr in sorted(qq):
                    nxt=[]
                    for r,a in parts:
                        inv=pow(a,-1,m)
                        for t in rr[:n]:
                            st=r+a*((t-r)*inv%m);s=a*m
                            if st+max(0,ceil(lo-st,s))*s<=hi:nxt.append((st,s))
                    parts=nxt
                    if not parts:break
                for r,s in parts:
                    stat['progressions']+=1
                    start=r+max(0,ceil(lo-r,s))*s
                    nmax=1+(hi-start)//s
                    if nmax>300 or stat['trials']+nmax>trial_limit:
                        open_.append((vec,e,start,hi,s,q0));continue
                    for p in range(start,hi+1,s):
                        stat['trials']+=1
                        if not possible(p,()) or gcd(p,X*D)!=1:continue
                        sig=C.R.C.sigma(p,e)
                        if any(C.R.C.valuation(sig,t)+C.R.C.valuation(data['out'],t)>a for t,a in data['r'].items()):continue
                        if tuple(C.R.C.valuation(sig,t) for t in ts)!=vec:continue
                        open_.append((vec,e,p,p,s,q0));stat['exact_emitters']+=1
    return stat,open_


def carrier_windows(data,env):
    # Reuse the exact kernel one return envelope at a time so its diagnostic
    # 20-window truncation can never hide a residue. Preserve the guards.
    windows=[];stats=Counter();unseen=[]
    for ids,q0 in sorted(env.items()):
        z=C.carrier(data,0,{ids:q0},budget=350000,early=False)
        stats.update(z['stats'])
        if not z['complete'] or z['open']!=len(z['remaining']):unseen.append(ids)
        windows.extend(z['remaining'])
    return stats,windows,unseen


def run(mode):
    data,env,free,report=projection('PA',10000001)
    if mode in ('carrier','check-carrier'):
        stat,win,unseen=carrier_windows(data,env[0]);Z=data['blocks'][0][2]
        assert not unseen
        # All geometric records use actual endpoints, not a sampled width.
        packet=dict(scope=report['scope'],Z=Z,stats=stat,windows=win)
        path=HERE/'H66Phi13Windows.json'
        raw=(json.dumps(packet,separators=(',',':'))+'\n').encode('ascii')
        if mode=='carrier':path.write_bytes(raw)
        else:
            import gzip
            from H66Lattice import GEOMETRY,verify
            frozen=path.read_bytes().replace(b'\r\n',b'\n')
            assert sha256(frozen.replace(b'\n',b'\r\n')).hexdigest()==GEOMETRY and frozen==raw
            cert=json.loads(gzip.decompress((HERE/'H66Phi13Polys.json.gz').read_bytes()))
            z=verify(packet,cert);assert z['closed'] and z['band_cuts']==10617
            q=C.carrier(data,1,env[1],budget=350000,early=False)
            assert q['complete'] and not q['open'] and not q['remaining']
            assert report['interior']==report['named']==0 and free
            print(json.dumps(dict(scope=report['scope'],phi13=z,phi67=q,remaining_roles=['free_exterior'],closed=False)),flush=True)
            return
        sizes=[tuple(len(str(v)) for v in (l,u,c,d,m)) for _,_,l,u,c,d,m in win]
        print(json.dumps(dict(count=len(win),singleton=sum(l==u and c==d for _,_,l,u,c,d,m in win),
            sizes_ranges=list(zip(map(min,zip(*sizes)),map(max,zip(*sizes)))),sha256=sha256(raw).hexdigest())),flush=True)
    else:
        stat,win=free_projection(data,free,floor=3)
        print(json.dumps(dict(count=len(win),stats=stat,sample=[(a[0],a[1],len(str(a[2])),len(str(a[3])),len(str(a[4]))) for a in win[:20] if len(a)>2])),flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mode',choices=('carrier','check-carrier','free'));a=ap.parse_args()
    run(a.mode)
