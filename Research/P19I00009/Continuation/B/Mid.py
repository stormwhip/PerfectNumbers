"""Bounded analytical owner-height cuts for f12 h52, h58, and h60."""
import argparse,json,sys
from pathlib import Path
import subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import BASE,E,O,R,domain,seed
from Roles import T,S,known,screen,part
from Low70 import prepare as prep70, P,Q,F,K
from H72V2High import reserve
from H70Lower import SPLIT
from Carrier import output,project,carrier
from H72V6 import FACT as P6
from H72V8 import FACT as P8

HINTS={52:(153717609251,), 58:(84017,), 60:(66491,192029,14687947)}
ACCEPTED={52:{38:'reserve'},60:{a:'primary' for a in (13,14,17,20,21,22,24,25,29,33)}|
          {a:'pair' for a in (26,28,30,32)}|{34:'reserve'}}


def build(h,a,b=None):
    assert __debug__ and h in domain() and h in HINTS
    # Reuses only the independently authenticated Pocklington/ECPP registry.
    prep70(2)
    root=seed(h)
    assert E.state(root) and all(O.owner_registry()(p) and part(S,h+1)%p==0 for p in HINTS[h])
    ps=E.split(root,P)
    assert a in ps
    rows={**root,P:a}
    if b is not None:
        second=Q.get(a,SPLIT.get(a,BASE[0]));assert b in E.split(rows,second)
        rows[second]=b
    hs=tuple(set(HINTS[h])|set(F.get(a,()))|set(K.get((a,b),()))|set({6:P6,8:P8}.get(a,())))
    return rows,hs,ps


def verify(h,a,b=None,mode='first',target='primary'):
    rows,hints,_=build(h,a,b);_,out,D=E.state(rows)
    names=known(rows,D,hints)
    status=reserve(rows,names) if not any(e%2 for e in rows.values()) else {'closed':False}
    info={'scope':[12,h,*(x for p,v in rows.items() if p not in seed(h) for x in (p,v))]}
    if status['closed']:return dict(info,why='reserve',**status)
    live=tuple(p for p in rows if p not in (T,S,19) and rows[p]>R.C.valuation(out,p))
    v=() if target=='pair' else live if target=='both' else live[-1:] if target=='latest' else live[:1]
    targets=(T,S,*v)
    if mode!='carrier':return dict(info,**screen(rows,targets,hints,layer=mode))
    data=output(rows,targets,names)
    env,pairs,free,div,cuts=project(data)
    objs=[carrier(data,j,g,budget=100000) for j,g in enumerate(env)] if len(free)==0 else []
    return dict(info,targets=targets,free=len(free),named=len(data['named_open']),interior=len(data['interior']),
                pairs=pairs,coord_cuts=cuts,carriers=[{k:v for k,v in w.items() if k!='remaining'} for w in objs],
                closed=not (free or data['named_open'] or data['interior'] or
                           any(not w['complete'] or w['open'] for w in objs)))


def reserve_batch():
    """Analytic mass-only scoped pass; no joint-cost fallback."""
    sums={}
    for h in HINTS:
        _,_,spectrum=build(h,2)
        marks=[]
        for a in spectrum:
            if a%2:continue
            rows,hints,_=build(h,a);_,_,D=E.state(rows)
            z=reserve(rows,known(rows,D,hints))
            if z['closed']:
                marks.append(a)
                print(json.dumps(dict(scope=[12,h,P,a],**z)),flush=True)
        sums[h]=dict(owner=P,spectrum=spectrum,closed_heights=marks,remaining=sorted(set(spectrum)-set(marks)))
    return sums


def verify_accepted():
    results={}
    for h,cuts in sorted(ACCEPTED.items()):
        _,_,spectrum=build(h,2)
        assert set(cuts)<=set(spectrum)
        for a,k in cuts.items():
            z=verify(h,a,mode='carrier' if k=='pair' else 'first',target='primary' if k=='reserve' else k)
            assert z['scope']==[12,h,P,a] and z['closed'] and (k!='reserve' or z['why']=='reserve')
            print(json.dumps(z,sort_keys=True),flush=True)
        results[h]={'scope':[12,h],'owner':P,'closed_heights':sorted(cuts),
                    'spectrum':spectrum,'remaining':sorted(set(spectrum)-set(cuts)),'whole_closed':False}
    assert all(z['remaining'] for z in results.values())
    return results


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('h',type=int,nargs='?',choices=tuple(HINTS));ap.add_argument('a',type=int,nargs='*')
    ap.add_argument('--reserve-batch',action='store_true');ap.add_argument('--accepted',action='store_true')
    ap.add_argument('--child',type=int);ap.add_argument('--mode',choices=('first','all','carrier'),default='first')
    ap.add_argument('--target',choices=('pair','primary','latest','both'),default='primary')
    ap.add_argument('--seconds',type=int,default=20);ap.add_argument('--worker',action='store_true');ap.add_argument('--check',action='store_true')
    u=ap.parse_args(); assert __debug__
    if u.accepted:
        assert u.h is None and not u.reserve_batch
        print(json.dumps(dict(status='OPEN',cells=verify_accepted()),sort_keys=True),flush=True)
        return
    if u.reserve_batch:
        assert u.h is None
        z=reserve_batch()
        if u.check:assert {h:d['closed_heights'] for h,d in z.items()}=={52:[38],58:[],60:[34]}
        print(json.dumps(z,sort_keys=True),flush=True)
        return
    if u.h is None:ap.error('a cell h is required unless --reserve-batch is given')
    if u.worker:
        a,=u.a; result=verify(u.h,a,u.child,u.mode,u.target)
        print(json.dumps(result),flush=True)
        if u.check:assert result['closed']
        return
    values=u.a or (32,30,28,26,24,22)
    for a in values:
        p=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(u.h),str(a),'--worker',
           '--mode',u.mode,'--target',u.target]
        if u.child is not None:p+=['--child',str(u.child)]
        if u.check:p+=['--check']
        try:subprocess.run(p,timeout=u.seconds,check=True)
        except subprocess.TimeoutExpired:
            if u.check:raise
            print(json.dumps(dict(h=u.h,a=a,status='TIMEOUT')),flush=True)


if __name__=='__main__':main()
