"""Rebuild late h58 owner-tree proof machinery on exact independent h60 seeds."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H58Fourth as W
import H58Fifth as U
from Tertiary60 import initial as h60,C
from H60LatticeMore import AFTER as PRE_LATTICE

AFTER={2:sorted(set(PRE_LATTICE[2])-{10}),4:sorted(set(PRE_LATTICE[4])-{4})}
assert AFTER=={2:[2,4,6,8],4:[2]}


def spectrum(q,r):
    assert r in AFTER[q]
    prev=W.ancestor
    def exact(b):
        assert b==q
        rows,hs,p,es=h60(b);assert rows[130027]==60 and rows[W.Q[2]]==q and p==C[q] and r in es
        return rows,hs,p,es
    W.ancestor=exact
    try:return W.check_new(r) if q==2 and r in (2,6,8) else W.initial(q)[2:]
    finally:W.ancestor=prev


def run(q,r,w,u=None,v=None,mode='carrier'):
    assert __debug__ and (q,r) in ((2,2),(2,4),(2,6),(2,8),(4,2)) and r in AFTER[q]
    prev=W.ancestor;seen=[]
    def checked(b):
        assert b==q
        rows,hs,p,es=h60(b)
        assert rows[130027]==60 and rows[W.Q[2]]==q and p==C[q] and r in es
        seen.append(b)
        return rows,hs,p,es
    W.ancestor=checked
    try:
        if u is not None:
            assert q==2 and r in (2,4) and w==2
            z=U.fifth(u,mode,r,sixth=v)
        else:
            assert v is None
            special=r if q==2 and r in (2,6,8) else None
            z=W.verify(q,w,mode,special)
    finally:W.ancestor=prev
    assert seen and z['scope'][:8]==[12,58,W.P,2,W.Q[2],q,C[q],r]
    z['scope'][1]=60;return z


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('q',type=int,choices=(2,4));p.add_argument('r',type=int)
    p.add_argument('w',type=int,nargs='+');p.add_argument('--u',type=int);p.add_argument('--v',type=int)
    p.add_argument('--mode',default='carrier');p.add_argument('--seconds',type=int,default=50);p.add_argument('--worker',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.worker:
        w,=a.w;z=run(a.q,a.r,w,a.u,a.v,a.mode)
        if a.check:assert z['closed']
        print(json.dumps(z,sort_keys=True),flush=True);return
    for w in a.w:
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.q),str(a.r),str(w),'--mode',a.mode,'--worker']
        if a.u is not None:cmd+=['--u',str(a.u)]
        if a.v is not None:cmd+=['--v',str(a.v)]
        if a.check:cmd.append('--check')
        try:subprocess.run(cmd,check=True,timeout=a.seconds)
        except (subprocess.TimeoutExpired,subprocess.CalledProcessError) as e:
            if a.check:raise
            print(json.dumps(dict(q=a.q,r=a.r,w=w,u=a.u,v=a.v,status='TIMEOUT' if isinstance(e,subprocess.TimeoutExpired) else 'GUARD')),flush=True)


if __name__=='__main__':main()
