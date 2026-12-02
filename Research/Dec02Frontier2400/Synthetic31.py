"""Refine the synthetic c=2 cofactor-power window by true emitter provenance."""
import json
from pathlib import Path
import subprocess
import sys

from VerifyThirtyOne import v
from ReverseJoin31 import join


def prove(scanner):
    Q=10**583
    v.census_squarefree_upgraded(Q)
    from PowerCofactor import A,C,L,R,K,X,phi,P
    # Only A yielded the synthetic 269 bin. For y of type p^2*u, u, p >= R,
    # (ker y)=u is prime; use both bound on y and the actual parity charge.
    entries=[]
    for h in range(2,6000,2):
        if R**h*Q*X>v.B:
            break
        for d in range(3,h+2,2):
            if (h+1)%d:continue
            r=max(R,v.iroot(Q-1,phi(d)))
            for c in range(2,h+1,2):
                if r**c*R>A:break
                if L*Q*K*R**2*r**(h-c)>v.B:continue
                raw=A//r**c
                if not R**3<=raw<R**4:continue
                if h==c:hi=v.iroot(A//R,c)
                else:hi=min(v.iroot(A//R,c), v.iroot(v.B//(L*Q*K*R**2),h-c))
                u=min(raw//R**2,v.B//(L*Q*K*R*r**(h-c)))
                if u>=R:entries.append((h,d,c,r,hi,u))
    assert [(h,d,c) for h,d,c,*_ in entries]==[(36,37,22),(42,43,26),(52,53,32)]
    upper_rough=max(entries[0][-1],entries[-1][-2])
    assert upper_rough<=360_000_000_000 and max(entries[0][-1],entries[-1][-2])>=R
    out=subprocess.run([str(scanner), '269',str(R),str(upper_rough),'240'], input=str(A)+'\n',
                       capture_output=True,text=True,check=True,timeout=245).stdout.strip()
    assert out.startswith(f'PASS 269 {R} {upper_rough} ')
    last=entries[1]
    # Since c is even, A=u*(r^(c/2)*p)^2. All these factors are 1 mod 538.
    rem=join(A,269,1,2,R,last[-1],P,cost_cap=150_000_000)
    return dict(entries=entries,rough=out,remaining=rem,all_excluded=bool(rem['excluded']))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Do not disable assertions')
    sys.set_int_max_str_digits(0)
    out=prove(Path(sys.argv[1]).resolve())
    Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(out,flush=True)
