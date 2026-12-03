"""Bind the new full h1 and h2 packets to unconditioned original second-row seeds."""
import gzip,sys,json,re
from pathlib import Path
from hashlib import sha256
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Stock import ROOT,D,T,S,verify_summary
from BigPrime import PrimeRegistry,prime64

def cold():
    certs={}
    for f in [ROOT/'Registry.json',*ROOT.glob('F2H*/*Registry.json'),*ROOT.glob('F2H8/Satellite/*Registry.json'),ROOT/'F2H8/Satellite/U10Owners.json',D/'Registry.json',D/'UsedOwners.json',D/'H1Owners.json',D/'C2Registry.json']:
        certs.update(json.loads(f.read_bytes())['ecpp'])
    rec=json.loads(gzip.decompress((D/'H2Grid.json.gz').read_bytes()));certs.update(rec['ecpp'])
    @cache
    def prime(n):
        if n<2**64:return prime64(n)
        return str(n) in certs and PrimeRegistry({str(n):certs[str(n)]})(n)
    for h,tree,expected in [(1,gzip.decompress((D/'H1Full.tree.gz').read_bytes()).decode(),1093),(2,rec['tree'],7111)]:
        s=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {S[2]} {h}\n';r=verify_summary(s,tree,registry=prime,collect_open=False);assert r.proved and r.open_leaves==0 and r.closed_leaves==expected;print(h,expected,sha256(tree.encode()).hexdigest(),flush=True)
if __name__=='__main__':cold()
