"""Bind immutable h4/h6 partial trees to independently enumerated exact seeds."""
import gzip,sys,json
from pathlib import Path
from hashlib import sha256
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent));from Stock import ROOT,D,verify_summary,split,S,T
from BigPrime import PrimeRegistry,prime64

def main():
    raw=(D/'Open46.json.gz').read_bytes();assert sha256(raw).hexdigest()=='44078306954e2ab8ee1ffedaf398681ae2c00f1387403f42c8f09098b850d9c3'
    packet=json.loads(gzip.decompress(raw));pool={}
    for p in (ROOT/'Registry.json',*ROOT.glob('F2H10/*Registry.json'),ROOT/'F2H6/RouteRegistry.json',D/'Registry.json',D/'C2Registry.json'):pool.update(json.loads(p.read_bytes())['ecpp'])
    pool.update(packet['ecpp'])
    @cache
    def prime(n):return prime64(n) if n<2**64 else str(n) in pool and PrimeRegistry({str(n):pool[str(n)]})(n)
    piv={4:147136328051,6:43534329360652033};live={};tails={}
    for h,p in piv.items():
        dom,tail=split([(19,30),(T,2),(S[2],h)],p);live[h]=set(dom)-({72,74} if h==4 else set());tails[h]=tail
    for h,e,tree in packet['trees']:
        p=piv[h];assert e in live[h] and prime(p) and (S[2]**(h+1)-1)//(S[2]-1)%p==0
        seed=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {S[2]} {h}\nexact {p} {e}\n';r=verify_summary(seed,tree,registry=prime,collect_open=False);assert r.proved and not r.open_leaves;live[h].remove(e)
    print(json.dumps(dict(open_heights={h:sorted(v) for h,v in live.items()},strict_tails=tails)))
if __name__=='__main__':main()
