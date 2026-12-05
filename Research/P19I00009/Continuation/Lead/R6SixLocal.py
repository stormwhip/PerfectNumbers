"""Short abundance/residue complements for main q and nested square owners."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from R6FourPrices import E,P,prod,mandatory_five

def check():
    assert __debug__;p=E.scope_data();assert p['scope']==[18,1] and 18 in p['v3_open'] and p['conditional_bans']==[7,11,13,31,43];ax,=mandatory_five((18,));assert 6 in ax['open'] and ax['owner']==5
    f=P.F|{3:18,5:6};x,y,d=P.state(f);Q=19531;R=127159831
    for q in (Q,1597,4241,363889):assert E.prime(q) and d%q==0
    assert E.prime(R) and P.R.C.sigma(Q,2)==3*R
    rows=f|{Q:2,1597:2,4241:2,363889:2};out=[]
    for q,h,t in [(Q,6,7),(Q,10,23),(Q,12,79),(Q,16,103),(Q,20,7),(Q,30,31),(Q,32,23),(Q,34,7),(R,6,7),(R,8,37),(R,10,67)]:
        assert E.prime(t) and P.R.C.sigma(q,h)%t==0
        if t in p['conditional_bans']:why='banned'
        else:
            m=rows|{q:h,t:2};assert prod(P.R.C.sigma(k,e) for k,e in m.items())>2*prod(k**e for k,e in m.items());why='abundance'
        out.append([q,h,t,why])
    return dict(scope=[18,1,3,18,5,6],q=Q,nested_square=R,cuts=out)
if __name__=='__main__':print(json.dumps(check()),flush=True)
