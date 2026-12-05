"""Last h32 G6 branch with optional exact additional compulsory sigma factor."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H32Joint as B
from Scope import registry
D=393255722927713813442452896881


def run(primary=True,mode='latest'):
    saved_setup,saved_known,old=B.setup,B.known,B.O.owner_registry
    new=registry((HERE/'H32G6Prime.json',))
    def setup():
        r=saved_setup();base=B.O.owner_registry();B.O.owner_registry=lambda:lambda p:new(p) or base(p)
        assert B.O.owner_registry()(D) and B.R.C.sigma(B.G,6)%D==0
        return r
    def known(r,d,h):
        assert r[B.G]==6 and d%D==0
        return saved_known(r,d,(*h,D))
    B.setup,B.known=setup,known
    try:return B.run(4,p=2 if primary else None,g=6,mode=mode,paid=True)
    finally:B.setup,B.known,B.O.owner_registry=saved_setup,saved_known,old


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('mode',choices=('latest','giant','both'));p.add_argument('--no-primary',action='store_true');p.add_argument('--seconds',type=int,default=110);p.add_argument('--worker',action='store_true');u=p.parse_args()
    if u.worker:print(json.dumps(run(not u.no_primary,u.mode),sort_keys=True),flush=True)
    else:
        try:
            z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,u.mode,*(['--no-primary'] if u.no_primary else []),'--worker'],timeout=u.seconds)
            if z.returncode:print('OPEN guard',flush=True)
        except subprocess.TimeoutExpired:print('OPEN timeout',flush=True)
