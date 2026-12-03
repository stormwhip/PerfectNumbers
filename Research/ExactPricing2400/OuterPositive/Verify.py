"""Cold exact class census and disjoint forest cuts over the upper positive band."""
from collections import Counter
from fractions import Fraction
from functools import cache
from hashlib import sha256
import gzip,json
from math import gcd,prod
from pathlib import Path
import sys
from time import perf_counter

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Caps import n,T,BASE,PREMIUM,loss,need,valuation
from Census import census
from VerifyOrigin25Layer import pocklington

EXPECTED={(0,1):4225,(0,2):28,(1,0):60189,(1,1):2348,(1,2):16,(2,0):10197,
          (2,1):311,(2,2):4,(3,0):1287,(3,1):36,(4,0):143,(4,1):4,(5,0):19,
          (6,0):1,(7,0):1}


@cache
def bank_cap(i,j,price):
    z=n.P**i*n.S**j
    return BASE//(z**78*(1 if price else PREMIUM**40)), n.B**40<<(2*loss(i,j))


def accepts(q,i,j,priced,w):
    a,b=bank_cap(i,j,priced)
    return a*q**200*w.numerator**2 > b*w.denominator**2


def net_tree(q,tree,priced,check,tail_price=None):
    used={q}
    def rooted(items,z,depth):
        need(type(items)==list and len(items)<=80 and depth<=8,'forest bounds')
        w=Fraction(1)
        for r,head,branches in items:
            need(type(r)==int and r>2 and r not in used and r not in n.REFUNDS and (not priced or r>T) and
                 gcd(r,n.X*n.D*n.BANS)==1 and z%r==0 and check(r),f'illegal owner {r}')
            used.add(r)
            need(type(head)==int and 0<=head<=12 and type(branches)==dict,'head bounds')
            v=valuation(z,r); lo=max(2,v+v%2); hi=lo+2*head
            if tail_price is None:
                try:
                    values=[n.net(r,hi)[0]]
                except AssertionError:
                    need(r**hi>n.B,'unproved monotone tail')
                    values=[]
            else:
                price=tail_price(r,hi)
                values=[] if price is None else [price]
            permitted=set()
            for a in range(lo,hi,2):
                o=(r**(a+1)-1)//(r-1)
                if gcd(o,n.BANS)!=1:continue
                permitted.add(str(a))
                m=n.P**valuation(o,n.P)*n.S**valuation(o,n.S)
                values.append(Fraction(r**(20*a),m**39)*rooted(branches.get(str(a),[]),o,depth+1))
            need(branches.keys()<=permitted and values and min(values)>=1,'illegal or negative named price')
            w*=min(values)
        return w
    return rooted(tree,n.sig(q),0)


def typed_pocklington(proof,depth=0):
    need(type(proof)==list and depth<=32,'invalid Pocklington witness type')
    for row in proof:
        need(type(row)==list and len(row)==4 and all(type(z)==int for z in row[:3]),
             'Pocklington parameters must be exact integers')
        typed_pocklington(row[3],depth+1)


def verifier(path=H/'Outer.json.gz',dual_tail=False,require_complete=True):
    need(__debug__,'assertions required by historical kernel')
    t=perf_counter(); sc=census()
    need(Counter((i,j) for _,i,j in sc)==EXPECTED,'census mismatch')
    eligible={q:(i,j) for q,i,j in sc}
    digest=sha256(path.read_bytes()).hexdigest()
    d=json.loads(gzip.decompress(path.read_bytes()),object_pairs_hook=n.unique_object)
    need(set(d)=={'roots','primes'},'schema')
    used=set()
    @cache
    def prime(r):
        if r>=2**64:
            need(str(r) in d['primes'],'missing large prime witness')
            used.add(str(r))
        rows=d['primes'].get(str(r),[])
        typed_pocklington(rows)
        pocklington(r,rows)
        return True
    if dual_tail:
        # Separate modular-numerator implementation, also used by NearPilot.
        sys.path.insert(0,str(H.parent/'NearPilot'))
        from Independent import tail
    done=set(); by=Counter(); by_price=Counter()
    for k,(priced,row) in d['roots'].items():
        q=int(k); need(type(priced)==bool and q in eligible and k==str(q),'out of scope')
        c=eligible[q]; w=net_tree(q,row,priced,prime)
        need(accepts(q,*c,priced,w),'non-strict price')
        if dual_tail:
            need(net_tree(q,row,priced,prime,tail)==w,f'independent tail discrepancy: {q}')
        done.add(q);by[c]+=1;by_price[priced]+=1
    need(used==d['primes'].keys(),'unused large primes')
    left=eligible.keys()-done
    if require_complete:
        need(not left and by==EXPECTED,'outer positive scope incomplete')
    upper=max(left,default=0)
    print('closed',len(done),'remaining',len(left),'max remaining q',upper,'price mix',sorted(by_price.items()))
    print('closed by class',sorted(by.items()),'remaining by class',sorted((Counter(EXPECTED)-by).items()))
    print('PASS',path.name,'sha256',digest,'elapsed',perf_counter()-t,flush=True)
    return {'closed':len(done),'remaining':len(left),'max':upper,'classCounts':dict(by)}


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path,nargs='?',default=H/'Outer.json.gz')
    p.add_argument('--dual-tail',action='store_true')
    p.add_argument('--partial',action='store_true',help='allow a deliberately partial ablation packet')
    a=p.parse_args(); verifier(a.path,a.dual_tail,require_complete=not a.partial)
