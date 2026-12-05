"""Final fixed-Euler sextic compulsory-owner sweep with grouped returns."""
import argparse,json,sys
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8SexticTail import branch,F,price
from PriceMitm import small_rows
from GroupedFast import lower
import X8SquareAxis as X

R=4548546156871
L=12077800432685634726601
H={2:(3,571,L),8:(3,3,37,571,577,33939245611),10:(23,),12:(79,157),16:(1327,),18:(712625610254419,),
   20:(3,113,571,614671,48852715003),22:(47,139,277,1013,4011319693)}


def run(selected):
    sc,B,st,c,b=branch(2);assert c.d%R==0 and F.certify(R)
    old,sm=F.certify,F.small_rows
    def cert(q):
        if q!=L:return old(q)
        opts=(522899023,48301481);D=prod(opts);assert (q-1)%D==0 and D*D>q and all(old(p) for p in opts)
        return all(any(pow(a,q-1,q)==1 and gcd(pow(a,(q-1)//p,q)-1,q)==1 for a in range(2,64)) for p in opts)
    F.certify,F.small_rows=cert,small_rows
    slow=X.lower;X.lower=lambda T,r,t,h:lower(T,r,t,h,B)
    live=[];out={}
    try:
        for e,ch,v in F.split(B,st,c,R):
            live.append(e)
            if selected and e not in selected:continue
            fs=H.get(e,());assert F.sigma(R,e)%prod(fs)==0 and all(cert(q) for q in fs)
            out[str(e)]=price(B,ch,v,b|set(fs));print(e,out[str(e)],flush=True,file=sys.stderr)
    finally:F.certify,F.small_rows,X.lower=old,sm,slow
    return dict(scope=sc,owner=R,live=live,results=out,open=[e for e in live if not out.get(str(e),{}).get('closed')],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',nargs='*',type=int);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height)
    if a.check:assert not a.height and z==json.loads(Path(__file__).with_name('X8SexticLastReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
