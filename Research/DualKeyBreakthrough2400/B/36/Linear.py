"""Linear Euler with per-representative emitter debit and compulsory-block reserve."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from Emitters import inside_euler

def solve(f):
    V,E=price2(rows,p);a,b=V.numerator,V.denominator;assert len(E)==1
    # V is a lower bound for X times any selected complement flow (discount over every subset).
    out={}; W=p**257; Rp=R0; count=0
    for j in range(198):
        y=p**j;u=y*y;list_a=[]
        for d3 in range(7):
            m=y*3**d3;lo=2*m-1
            def check(q):
                # exact integer comparisons raised to f. Never multiply two independent N bounds directly.
                # if internal Euler, D/q reserved, as c=v_q(D)=1; external q leaves full D.
                bad_in=a**f*D*q**(f-1)>(b*B*u)**f
                bad_out=a**f*D*q**f>(b*B*u)**f
                ex0=X*D*Rp*q*2*q>3*B
                # internal emitter: either prior monetary balance or simultaneous exclusion for every residual v.
                z0=X*D*q*q*y > B*max(W,q)*(W//y+4)
                # emitter removes at most r^c <= D/Rp from D-reserve; trivial unused block >=Rp.
                # N>2Xq²p^v/3, N>2V q²/(3 y² p^v) * Rp^(1/f) and remove own block's r^c from the reserve.
                z1=(4*a*X*q**4)**f*Rp>(9*b*B**2*u)**f
                # exterior emitter disjoint from the whole ordinary D support for its monetary bound;
                # first reserve-free emitter inequality, second q^2 multiplied with intact D reserve.
                z2=(4*a*X*D*Rp*q**4)**f*D>(9*b*B**2*u)**f
                return bad_in,(bad_out or (ex0 or z2) and (z0 or z1))
            bIn,bOut=check(max(5,lo));
            k=2;left=False
            for z in range(160):
                q=m*k-1
                k+=4
                if q<5:continue
                bIn,bOut=check(q)
                # ignoring q primality when ruling out all larger q by monotonic bounds
                if bOut and (bIn or not inside_euler(lo,m,D)):break
                if (bIn or D%q) and bOut:continue
                if D%q==0 and not bIn:pass
                if gcd((q+1)//(2*m),3*p*prod(BAN))!=1 or any(q!=t and q%t==0 for t in SMALL):continue
                if q.bit_length()<300 and pow(2,q-1,q)!=1:continue
                left=True;break
            else:left=True
            if left:list_a.append(d3)
        if list_a:out[j]=list_a
    print('linear f',f,'open depths',len(out),'range',min(out),max(out),'pairs',sum(map(len,out.values())),flush=True);return out
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);f=int(sys.argv[1]);r=json.loads(json.dumps(solve(f)));path=H/f'Linear{f}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(r,separators=(',',':'))+'\n',encoding='utf8')
    else:assert r==json.loads(path.read_bytes())
