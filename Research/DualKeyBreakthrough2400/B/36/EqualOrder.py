"""Efficient residual tariff for equal cubic orders: joint CRT and top-k cumulative discounts, without materializing every pair's power. Shared cubic exponent: require wP=wq=2, hence r<M on deficits. Different odd orders have separable budgets o−1 and an optional cubic carve-out."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from math import lcm
from itertools import product

def joint3(h,q,a):
    P=398581;cc=h-1;rr=((3,6),(1093,2),(P,h));fx,_,X,S,D,_=get_context(rr);wp,wq=2,2;os1=[o for o in divisors(P-1) if o%2 and o>1];os2=[o for o in divisors(q-1) if o%2 and o>1];fmax=(B//X).bit_length();smax=0
    while q**(smax+1)<=fmax+1:smax+=1
    assert P>fmax+1
    # Use pre-existing full enumeration for any uneven root union with length < total=4: only h=2 is special. It has both active cubic orders exactly; if only one active, surplus constraints remain valid independently. For h>=4 and actual deficit either r^h<P^(4u) or r^h<q^(4v); each upper envelope can be enumerated using a single axis (r<m unless length-shift, which may add q), as in HighJoint.
    from HighJoint import price
    return price(q,a,h)
