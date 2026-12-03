"""Stand-alone strict 180 ordinary-mass component for Q520. No probable-prime acceptance."""
from pathlib import Path
from functools import cache
from math import prod,gcd
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import PairedMass as M;import SmallBudget as S;import SatellitePrimes as SP

def run():
    M.pinned('Budget75Q573Both.json',M.BOTH_PIN,M.BOTH_R,[646176364,1697759404]);rs=json.loads((H/'Mass180Proofs.json').read_bytes());book={};sat=set()
    @cache
    def prime(n):
        if M.prime(n):return True
        rr=rs.get(str(n));
        if not rr:return False
        f=prod(p**e for p,e,a in rr);return len({p for p,e,a in rr})==len(rr) and all(1<p<n and e>0 and 1<a<n and prime(p) and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1 for p,e,a in rr) and (n-1)%f==0 and f*f>n
    for r,e,ss in json.loads((H/'Mass180Owners.json').read_bytes()):
        S.need((r,e) not in book and prime(r) and r not in S.FIX+S.BAN and e>0 and e%2==0 and len(ss)==len(set(ss)),'invalid source');book[r,e]=ss
        for p in ss:
            S.need(prime(p) and p not in S.FIX+S.BAN and p<10**520 and S.D%p and S.sig(r,e)%p==0,'invalid exact supplier');
            if p>=M.BOTH_R:sat.add(p)
    old=SP.certified;SP.certified=prime
    try:z=S.verify(10**180,extras=book,eu_min=10**520,owner_cap=M.BOTH_R-1,block_roughness=M.BOTH_R,satellites=sat,distinct_free=True)
    finally:SP.certified=old
    S.need(z['nodes']==1574796,'changed DFS traversal');return dict(rows=len(book),outside=len(sat),mass=z)
if __name__=='__main__':print(json.dumps(run()),flush=True)
