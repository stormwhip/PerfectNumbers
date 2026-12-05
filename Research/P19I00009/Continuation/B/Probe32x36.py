"""Bounded exact owner-height discovery and standalone replays for f12 h32 or h36."""
import argparse,json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import BASE,E,O,R,domain,seed
from Low70 import prepare as authenticate
from Roles import T,S,known,screen,part
from H72V2High import reserve
from math import prod

P=BASE[1]
FACTORS={32:{3:(3,7,7,829,138739),11:(23,),33:(67,3376678933)},36:{37:(6661,)}}
CUTS={32:{25:2808,29:3017,33:3082,37:3210,41:3433,45:2450},
      36:{21:2673,25:2834,29:3042,33:3108,37:3236,45:None}}


def replay():
    out={}
    for h,cuts in CUTS.items():
        _,_,spectrum=setup(h)
        assert set(cuts)<=set(spectrum)
        for a,floor in cuts.items():
            z=cut(h,a,pair=(a==45))
            assert z['scope']==[12,h,P,a] and z['closed']
            if floor is None:assert z['why']=='odd'
            else:assert z['why']=='fixed_euler' and z['floor']==floor
            print(json.dumps(z,sort_keys=True),flush=True)
        residual=sorted(set(spectrum)-set(cuts));assert len(residual)=={32:29,36:28}[h]
        out[h]=dict(scope=[12,h],owner=P,closed_heights=sorted(cuts),remaining=residual,whole_closed=False)
    return dict(status='OPEN',cells=out)


def setup(h):
    assert __debug__ and h in domain() and h in FACTORS
    authenticate(2)
    prime=O.owner_registry(); root=seed(h)
    assert all(prime(p) and part(S,d)%prod(f)==0 for d,f in FACTORS[h].items() for p in f)
    if h==32:assert part(S,3)==prod(FACTORS[h][3])
    _,_,D=E.state(root); assert prime(P) and R.C.valuation(D,P)==1
    return root,tuple(p for f in FACTORS[h].values() for p in f),E.split(root,P)


def cut(h,a,pair=False):
    r,fs,spectrum=setup(h);assert a in spectrum
    rows={**r,P:a};_,out,D=E.state(rows)
    z=reserve(rows,known(rows,D,fs)) if a%2==0 else {'closed':False}
    if z['closed']:return dict(scope=[12,h,P,a],why='reserve',**z)
    targets=(T,S) if pair or rows[P]<=R.C.valuation(out,P) else (T,S,P)
    z=screen(rows,targets,fs,layer='first')
    return dict(scope=[12,h,P,a],**z)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('h',type=int,nargs='?',choices=tuple(FACTORS));parser.add_argument('heights',type=int,nargs='*')
    parser.add_argument('--accepted',action='store_true')
    parser.add_argument('--seconds',type=int,default=15);parser.add_argument('--worker',action='store_true')
    parser.add_argument('--pair',action='store_true');parser.add_argument('--check',action='store_true')
    a=parser.parse_args();assert __debug__
    if a.accepted:
        assert a.h is None and not a.heights
        print(json.dumps(replay(),sort_keys=True),flush=True);return
    if a.h is None or not a.heights:parser.error('h and one or more heights are required without --accepted')
    if a.worker:
        e,=a.heights; z=cut(a.h,e,a.pair);print(json.dumps(z),flush=True)
        if a.check:assert z['closed']
    else:
        for e in a.heights:
            args=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.h),str(e),'--worker']
            if a.pair:args.append('--pair')
            if a.check:args.append('--check')
            try:subprocess.run(args,check=True,timeout=a.seconds)
            except subprocess.TimeoutExpired:
                if a.check:raise
                print(json.dumps(dict(scope=[12,a.h,P,e],status='TIMEOUT')),flush=True)


if __name__=='__main__':main()
