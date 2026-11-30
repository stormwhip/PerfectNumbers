"""Full exact original paired domain and both infinite coordinate tails, rebuilt independently.
Compare every set against four independently frozen receipts; does not pretend set membership verifies arithmetic.
"""
from pathlib import Path
import json,gzip,sys
from math import gcd,prod,isqrt
from GridCheck import p,s,t,B,sig,strip,val
R=Path(__file__).resolve().parents[2];P=R/'UnifiedEvening2400/TwoPivots'

def main():
    A=sig(7,486);X=7**486;assert A%(s*t)==0 and gcd(A//(s*t),s*t)==1 and s%4==t%4==3
    def tail(z):
        n=1
        while X*(A//z)*z**n<=B:n+=1
        return n
    hi=tail(s);hj=tail(t);assert (hi,hj)==(286,175)
    ds=set()
    for i in range(2,hi,2):
        for j in range(2,hj,2):
            rows={p:486,s:i,t:j};ys=A*sig(s,i)*sig(t,j);x=prod(z**h for z,h in rows.items());d=strip(ys,p*s*t)
            if x*d>B or ys>2*x or ys%19==0 or any(ys%z**(h+1)==0 for z,h in rows.items()):continue
            assert val(ys,s)==1 and 0<=j-val(ys,t)<=85;ds.add((i,j))
    manifest=json.loads((P/'Ledger.json').read_bytes());final=set(map(tuple,manifest['open']['7']));inter=set(tuple(map(int,n.split(','))) for n in json.load(gzip.open(P/'Grid7.json.gz'))['cases']);assert len(ds)==1517 and len(final)==544 and len(inter)==68 and final.isdisjoint(inter) and (inter|final)<=ds
    old=ds-(inter|final);assert len(old)==905;previous={(6,50),(44,24),(4,50),(50,8),(44,20),(16,40)};curr=final-previous;assert len(curr)==538
    book=json.loads((R/'Conserved2400/C/Result.json').read_bytes());closed=set(tuple(map(int,n.split(','))) for n in book['closed']);left=set(tuple(map(int,n.split(','))) for n in book['left']);assert not closed&left and closed|left==curr
    print('X·(A/z)·z^u >B strictly from',hi,hj,'original=1517 old=905 overlay=68 left544 PR19=6 input538')
if __name__=='__main__':
    assert __debug__;main()
