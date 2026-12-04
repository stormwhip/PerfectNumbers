"""Additive h32 pricing on the remaining Q4/Q6 side axes; frozen replay untouched."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H32Joint as B
from Scope import E,O,R,registry
from Roles import known


def run(q,g,h=None,p=None,*,mode='latest',paid=True):
    assert q in (4,6) and g in (2,6,8) and ((g==2 and h==6) or (g!=2 and h is None))
    inherited=B.known
    add=(206691521,) if h==6 else ()
    def known_more(rows,d,hs):
        if add:
            assert rows[B.H]==6 and R.C.sigma(B.H,6)%206691521==0 and O.owner_registry()(206691521)
        return inherited(rows,d,(*hs,*add))
    B.known=known_more
    try:return B.run(q,p=p,g=g,hh=h,mode=mode,paid=paid)
    finally:B.known=inherited


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('case',nargs='+');p.add_argument('--mode',choices=('latest','both','primary'),default='latest')
    p.add_argument('--seconds',type=int,default=90);p.add_argument('--worker',action='store_true');u=p.parse_args()
    for a in u.case:
        if u.worker:print(json.dumps(run(*(int(x) if x else None for x in a.split(':')),mode=u.mode),sort_keys=True),flush=True)
        else:
            try:
                child=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,a,'--mode',u.mode,'--worker'],timeout=u.seconds)
                if child.returncode:print('OPEN guard',a,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',a,flush=True)
