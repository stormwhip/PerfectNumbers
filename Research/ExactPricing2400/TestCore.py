"""Cold deterministic unit regressions for pricing's low-level proof guards.

python -I -S -B Research/ExactPricing2400/TestCore.py
"""
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Hensel import smallest_root
from Pricing import (B, EULER_KEY, Q, Dual, State, combine, decode_key,
                     encode, exact_cap, logn, logratio, need, residue_key,
                     sigma, trialprime, val)


def check():
    need(exact_cap(3)==5030 and 3**5030 <= B < 3**5031,'global cap')
    for a,b in product((1,3,5,7),repeat=2):
        need(decode_key(residue_key(a)^residue_key(b)) == a*b%8,'group encoding')
    for a,b in product((1,5,23,71,127),repeat=2):
        chars = (7,11,19,31)
        need(decode_key(residue_key(encode(a,chars))^residue_key(encode(b,chars))) == encode(a*b,chars),
             'Legendre encoding')
    need(combine({EULER_KEY:10},{EULER_KEY:20})=={},'two Euler slots')
    need(combine({0:0,EULER_KEY:3},{0:0,EULER_KEY:2})=={0:0,EULER_KEY:2},'best one Euler')
    u,v = logn(2)
    for n in range(1,301):
        lo,hi = logn(2**n)
        need(lo<=n*v and hi>=n*u and lo<=hi and hi-lo<10, 'power-of-two log')
    for n in range(3,100):
        lo,hi = logratio(n,n-1)
        need(lo<=logn(n)[1]-logn(n-1)[0] and hi>=logn(n)[0]-logn(n-1)[1], 'ratio interval')
    # Trial enumeration validates all small exterior Hensel classes here;
    # includes the exact order-one / high-index return case where useful.
    for t,d in ((7,3),(13,2),(13,3),(13,4),(13,6),(13,12)):
        for k in (1,2,3):
            for euler in (False,True):
                r = smallest_root(t,d,k,23,frozenset({23,29,37}),(),euler)
                step = 4 if euler else 2
                def legal(p):
                    return (p not in (23,29,37) and p%step==1 and pow(p,d,t**k)==1 and
                            all(pow(p,d//l,t)!=1 for l in range(2,d+1) if d%l==0 and trialprime(l)))
                need(legal(r) and all(not legal(p) for p in range(23,r)),'least lift')
    need(val(sigma(127,6),7)==1 and val(sigma(127,6),43)>0 and 7%49 != 0,'cross-order guard')
    s = State([(13,6)],{'roots':[],'owners':[],'head':2},trialprime,[3],(13,3),3)
    # Probe both named-tail endpoint direction and direct rejection when
    # positive outside-return multipliers could exhaust the budget.
    need(Dual(s,Q,(1,0),0,(0,0,0)).lower() is None,'exterior double charge rejection')
    relaxed = Dual(s,Q,(0,-2*Q),0,(0,0,0))
    rows,tail = s.options(3,1,0)
    need(rows and tail and relaxed.node(3,1)[0] < 0,'finite negative-slope tail')
    need(s.completion(1,False,False)==0,'unit complement')
    need(s.completion(3,True,False)>0,'nontrivial square complement')
    print('PASS: log intervals, Hensel/overlap, Euler, paid-exterior, negative-tail and completion guards')


if __name__=='__main__':
    check()
