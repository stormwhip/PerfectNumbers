"""Validate the low-lying 19,222 witnesses from the public compressed data."""
from pathlib import Path
import json,sys
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from verify import S,val
from extra_forest import packet,transfer,ck
from named import calc as names
from kernel_flow import calc as kernels
from forest_flow import calc as tops

def check():
    assert names()==json.loads((here/'named.json').read_bytes()) or json.loads(json.dumps(names()))==json.loads((here/'named.json').read_bytes())
    ker=kernels();assert json.loads(json.dumps(ker))==json.loads((here/'kernel-flow.json').read_bytes());assert json.loads(json.dumps(tops(3)))==json.loads((here/'fourth-topup.json').read_bytes())
    d=json.loads((here/'third-seed.json').read_bytes());o=packet['branches'][2];br=dict(o,roots=sorted(set(o['roots'])|set(d['roots'])),owners=o['owners']+d['add'],head=d['head']);P=[tuple(v) for v in br['prefix']]
    # Frequencies permitting maximal 19 depths depend only on arithmetic; all caps rederived.
    def candidates(p,a):
        X,Sprod,s,D=ck.state(P);c=val(D,p);h=c;r=[]
        while X*D*p**(h-c)<=ck.B:
            if not h%2 or p%4==h%4==1:
                Y=X*p**h;A=Sprod*S(p,h);D1=(s*(S(p,h)//(1+h%2)));D1//=ck.gcd(D1,Y)
                if A<=2*Y and ck.gcd(Y,D1)==1 and Y*D1<=ck.B and val(S(p,h),19)==a and transfer(br,[(p,h)])<=ck.B:r.append(h)
            h+=1
        return r
    assert candidates(11,2)==[56] and candidates(2677,1)==[8,26] and candidates(371183958661,1)==[8]
    assert [ck.floor10(transfer(br,[(11,56),(2677,h),(371183958661,8)])) for h in [8,26]]==[2414,2556]
if __name__=='__main__':check();print('PASS fourth kernel and third joint 19 supply <=3')
