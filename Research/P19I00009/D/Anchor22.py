"""Disjoint emitter price on the frozen a22/47^2 original tuple."""
import argparse,hashlib,json,sys
from fractions import Fraction
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ExteriorH6 as H


def x4_rule():
    from functools import cache
    fixed=H.ROWS.copy(); assert fixed[47]==4
    X,out,D=H.state(fixed)
    support={3,11,13,31,43,14621}
    assert all(D%p==0 and H.K.T.O.owner_registry()(p) for p in support)
    base=Fraction(out,X)
    def abundance(extra):
        S=support|extra.keys()
        return min(base*prod(Fraction(H.R.C.sigma(r,e),r**e) for r in S
                        for e in (max(extra.get(r,1),1 if q==r else 2),))
                   for q in (None,*(r for r in sorted(S) if r%4==1)))
    bans=(5,7,17,23,29)
    assert all(abundance({p:1})>2 for p in bans)
    assert abundance({3:4})>2 and H.R.C.valuation(out,3)==1
    banned=prod(bans)
    @cache
    def admissible(r,e,targets,gaps,rows_key,output):
        # Take always the exact x4 basis; these restrictions are never used
        # at another height. The entire ordinary/one-Euler local sigma is tested.
        assert dict(rows_key)==fixed and output==out
        z=H.R.C.sigma(r,e)
        if r in bans or gcd(z,banned)>1 or H.R.C.valuation(z,3)>1 or r==3 and e!=2:return None
        return H.K.admissible_ratio(r,e,targets,gaps,fixed,out)
    def wrapped(r,e,targets,gaps,rows,output):
        return admissible(r,e,tuple(targets),tuple(gaps),tuple(rows.items()),output)
    return wrapped


def main():
    assert __debug__; sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser();p.add_argument('--windows',action='store_true');p.add_argument('--check',action='store_true');p.add_argument('--baseline-x4',action='store_true');p.add_argument('--height',type=int,choices=(2,4,6,8,10,12),default=2); a=p.parse_args()
    frozen=(H.R.HERE/'Paired/H6Overlay2Receipt.json').read_bytes(); z=json.loads(frozen)
    assert hashlib.sha256(frozen.replace(b'\r\n',b'\n')).hexdigest()=='7ef8acefe560dc58635a8385ab84fca185c00390e004154c074d2809cb706390'
    assert z['remaining']['22']==[47,[2,4,6,8,10,12,16]]
    all_factors={2:(37,61),4:(11,31,14621),6:(43,256128979),8:(19,37,61,567332587),10:(134707,398959160491),12:(53,2237,14050609,71265169)}
    factors=all_factors[a.height]
    assert prod(factors)==H.R.C.sigma(47,a.height) and all(H.K.T.O.owner_registry()(r) for r in factors)
    H.ROWS.pop(H.P);H.ROWS.pop(137);H.ROWS[H.A]=22;H.ROWS[47]=a.height;H.TARGETS=(H.S,H.A,H.T)
    # Keep previously certified x2 comparator inputs exactly unchanged.
    hints=tuple(r for r in factors if r not in H.ROWS) if a.height!=2 else ()
    kwargs={'admissible':x4_rule()} if a.height==4 and not a.baseline_x4 else {}
    old,new,inter,gaps,costs,raw,ref,old_inter,tests=H.upper_windows(hints,**kwargs)
    z=dict(old=len(old),new=len(new),internals=sum(map(len,inter.values())),old_internals=old_inter,high_floor=len(str(int(raw/ref)))-1,owners=list(costs),gaps=list(gaps),largest=max((b for a,b in new.values()),default=0),windows=[[list(ix),str(lo),str(hi)] for ix,(lo,hi) in new.items()])
    frozen_name='Anchor22Receipt.json' if a.height==2 else f'Anchor22X{a.height}{"Bans" if a.height==4 and not a.baseline_x4 else ""}Receipt.json'
    if a.check and a.height==2:assert z==json.loads(Path(__file__).with_name(frozen_name).read_bytes())
    # Tiny exact postpass: reject only if every possible odd multiplier fails
    # a Fermat test. Other windows and any surviving candidate remain open.
    finite=[]
    for ix,(lo,hi) in new.items():
        if hi-lo>5000:continue
        M=prod(t**j for t,j in zip(H.TARGETS,ix))
        if all(pow(2,2*M*k-2,2*M*k-1)!=1 for k in range(lo,hi+1,2)):
            finite.append(list(ix))
    if a.height==2:assert finite==[[2,21,0],[4,12,0]]
    else:z['height']=a.height
    z['finite_exterior_excluded']=finite
    z['exterior_remaining_after_finite']=len(new)-len(finite)
    if a.check and a.height!=2:assert z==json.loads(Path(__file__).with_name(frozen_name).read_bytes())
    if not a.windows:z.pop('windows')
    print(json.dumps(z))

if __name__=='__main__':main()
