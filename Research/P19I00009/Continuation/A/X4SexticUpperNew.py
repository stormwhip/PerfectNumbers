"""Extra exact authenticated x4 h36/h40 support, without changing mid proofs."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X4SexticMid as M
from BigPrime import PrimeRegistry

FACT={36:(223,2591,706177561,6024346919593,4810906547962315886233,105400086914545079869),
      38:M.N[38]+(17110193263757698045067023,1396798650704503640818120746474074178119152357167529834125221915002591021219),40:(83,74292637859255946443,18589630341685369297)}


def run(e):
    name='X4Sextic38Chains.jsonl' if e==38 else 'X4SexticUpperExactChains.jsonl';p=Path(__file__).with_name(name)
    d={str(z[0][0]):z for ln in p.read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)}
    if e==38:assert M.sigma(M.Q,e)==M.prod(FACT[e])
    R=PrimeRegistry(d);assert all(R(int(n)) for n in d)
    old,N=M.registry,M.N
    def bank():
        r=old()
        return lambda q:R(q) if str(q) in d else r(q)
    M.registry,M.N=bank,N|FACT
    try:return M.run(e,'carrier')
    finally:M.registry,M.N=old,N

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int,choices=tuple(FACT));p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X4SexticUpperNew{a.height}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
