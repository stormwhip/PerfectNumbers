"""Second strictly stronger ordinary input mass for the large-Euler contradiction. Not a net price."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import PairedMass as M;import SmallBudget as S;import SatellitePrimes as SP

def run(q=510):
    M.pinned('Budget75Q573Both.json',M.BOTH_PIN,M.BOTH_R,[646176364,1697759404]);book={};sat=set()
    for name in ('MassOwnersPaired.json','MassBoost.json','Mass190Boost.json'):
        for r,e,ss in json.loads((H/name).read_bytes()):
            S.need(M.prime(r) and e>0 and not e%2 and r not in S.FIX+S.BAN,'invalid source');dst=book.setdefault((r,e),set())
            for p in ss:
                S.need(M.prime(p) and 3<=p<10**q and p not in S.FIX+S.BAN and S.D%p and S.sig(r,e)%p==0,'invalid satellite');dst.add(p)
                if p>=M.BOTH_R:sat.add(p)
    orig=SP.certified;SP.certified=M.prime
    try:z=S.verify(10**190,extras=book,eu_min=10**q,owner_cap=M.BOTH_R-1,block_roughness=M.BOTH_R,satellites=sat,distinct_free=True)
    finally:SP.certified=orig
    return dict(q=q,rows=len(book),outside=len(sat),mass=z)
if __name__=='__main__':print(json.dumps(run()),flush=True)
