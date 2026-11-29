"""Necessary lower bounds for sqrt(largest square divisor of D), given max suppliers."""
import sys,math,json
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from verify import row,rows,S

def calc():
    t,h,X,L,D,c=row(*rows[3]);B=10**2400;A=math.prod(S(p,k) for p,k in zip(t,h));E=math.prod(p**k for p,k in zip(t,c));U=json.loads((here.parent/'C'/'Fourth.json').read_text())['J_upper'];blocks=[]
    for p,k in zip(t,h):
        G=S(p,k)
        for q in t:
            while G%q==0:G//=q
        blocks.append(G)
    assert math.prod(blocks)==D
    gpair=[math.gcd(a,b) for i,a in enumerate(blocks) for b in blocks[i+1:]]
    # gcd-free square-free kernels can still be nontrivial. For Euler alpha>=5 and δ>1,
    # if blocks coprime, δ^5 divides one block; floor fifth root by binary search.
    def rt(x,e):
        l=0;r=1<<(1+(x.bit_length()//e))
        while r>l+1:
            m=(l+r)//2
            if m**e<=x:l=m
            else:r=m
        return l
    dmax=max(blocks);d5=rt(dmax,5) if all(g==1 for g in gpair) else rt(D,5);out={}
    for n in range(2,9):
        # J_I>=E L A/(2BX) * k/δ. Since k=D/g², obtain g²δ>= E L A D/(2BX U^n).
        num=E*L*A*D;den=2*B*X*U**n;out[n]={}
        for case,delta in [('all',dmax),('Euler>=5',d5),('no_discount',1)]:
            lim=(num+den*delta-1)//(den*delta);out[n][case]=math.isqrt(lim-1)+1
    return {'gcds':gpair,'D_digits':len(str(D)),'square_root_min_by_source_count':out}
if __name__=='__main__':print(json.dumps(calc(),indent=2))
