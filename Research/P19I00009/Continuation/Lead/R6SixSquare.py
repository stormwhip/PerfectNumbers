"""Six-height compulsory 19531^2 branch, split its mandatory output prime."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from R6ThreeCaps import check,E,P
Q=19531;R=127159831
ROWS={2:(7063513,763058587),4:(251,267431,139604741,5580127603378541),12:(1613,)}

def run(hs):
    assert __debug__ and Q==P.R.C.sigma(5,6) and E.prime(Q) and 3*R==P.R.C.sigma(Q,2) and E.prime(R)
    rows=[]
    for h in hs:
        assert h==14 or h in ROWS;qs=ROWS.get(h,());t=None if h==14 else h
        z=check([6],701,65536,[0,2000,4000,8000],Q,2,2,(R,),[(R,h,t,qs)]);r,=z['results'];rows.append(dict(height=h,tail=t is None,result=r,stats=z['stats']))
    return dict(scope=[18,1,3,18,5,6,Q,2],owner=R,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('hs',type=int,nargs='+');a=p.parse_args();print(json.dumps(run(a.hs)),flush=True)
