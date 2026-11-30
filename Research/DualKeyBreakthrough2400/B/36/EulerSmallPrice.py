"""Cheap high Euler candidates p=5,17,... must actually receive every one of their large exact exponents from the remaining ordinary inputs."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from functools import cache

def prove(h):
    rr=((3,6),(1093,2),(398581,h));fx,_,X,S,D,bl=get_context(rr);data=json.loads((H/f'Heights-{h}.json').read_bytes());rem=[];Ulist={}
    for a,ls in data['small_rows']:
        new=[]
        for q in ls:
            if q>301:new.append(q);continue
            # q's ordinary sources either r=1 mod q (always length LTE) or nontrivial odd order. Uniform weight at most the minimal cost of a primitive unit; exclude p=2.
            orders=[o for o in divisors(q-1) if o%2 and o>1];w=min([q-1,6]+[o-1 for o in orders]);
            # If no odd nontrivial order (Fermat prime), every supplier is r=1 mod q and exponent+1 divisible by q^b; each primitive marginal r^((q-1)q^(b-1)) over an ordered list of disjoint inputs. Omit primality tests to relax possibilities safely, but restrict forbidden outputs.
            if not orders:
                vs=[];limit=60
                for t in (range(2,20000,2) if q not in Ulist else ()):
                    r=q*t+1
                    if r in fx or r in BAN or not prime(r) or any(sig(r,q-1)%z==0 for z in BAN):continue
                    for k in range(1,10):
                        e=(q-1)*q**(k-1)
                        if (r.bit_length()-1)*e>limit*4 or r**e>10**limit:break
                        vs.append(r**e)
                top=(20000*q+1)**(q-1);U=min(10**limit,top)
                # Each unenumerated source or high marginal costs at least U. Count the cheapest real marginals + phantom units, allowing non-prefix choices.
                if q not in Ulist:Ulist[q]=sorted([v for v in vs if v<U])
                cost=prod((Ulist[q]+[U]*a)[:a]);delta=a-vp(S,q);assert delta==a # q<rough, q outside fixed outputs
                if X*q**a*cost>B:continue
            else:
                # universal weak weighted tariff on the single target, same weight as min odd order -1; enumerate at most plausible base budget and exact divisible order. Use weight2 once, all refunded shared cost belongs to disjoint q emitters outside X,q.
                if q not in Ulist:
                    # Treat entire possible height as cap; computing massive q^3000 roots on every target is unnecessary: cap crude by q^a <= B/X and there are very few q.
                    cap=max(z for z,sub in data['small_rows'] if q in sub);legal=((3,6),(1093,2),(398581,h),(q,cap));# cap must satisfy actual parity if passed to get_context; instead use 2k and DROP support/output cutoff, generic price below
                    Ulist[q]=1 # no use until certified
                pass
            new.append(q)
        if new:rem.append((a,new))
    out={'kept_unscanned':data['kept_unscanned'],'small_rows':rem};print('small Euler',h,'max',max([a for a,l in rem]+data['kept_unscanned']),'largest',rem[-3:],flush=True);return out
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);h=int(sys.argv[1]);x=json.loads(json.dumps(prove(h)));path=H/f'SmallPrice-{h}.json';
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(x,separators=(',',':'))+'\n',encoding='utf8')
    else:assert x==json.loads(path.read_bytes())
