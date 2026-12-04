"""Exact newly authenticated Φ31 support refinement on live x30 h2 descendants."""
import json,sys,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30LastAxis import run as axis,F,V,problem,sigma,registry
from X30TwoOwners import run as nested,FS,WR
P=4342994331541
B16=(443,99689,139367,2126156325210176088275418517,123571212237402101075834977232377)
PLUS={16:B16,18:(761,1103,2330939262612551554757,877649383304633782901816005346791404240063292898474567),22:(47,13342393,35139008773983463,87875661621919000711335964925359317514363315226386723516596002234538235309),24:(11,33521,3058307844491,76850837975491201,23726791006352016662973851689289930647290009322871787178482989184220659401),28:(59,929,1451,382511,801006577747,618220524577267,5871552502685075533,63729404756658314044107657073,411343467914539375837053418433561720531),30:(311,52081,25059702047959)}


def run(h,sel,crt,full16=False):
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X30TwoNineReceipt.json').read_bytes());assert p0['scope']==[2,6,2,719850697,30,54251,2] and p0['owner']==V[2]
    u,_,B,s,c=problem(30);r=next(q for q,e in s.exact if e==30 and q==719850697)
    assert u==54251 and c.d%P==0 and sigma(r,30)%P==0 and registry()(P) and pow(r,31,P)==1 and r%P!=1
    # Add a proved compulsory factor rather than a factor of one fixed outgoing sigma.
    import X30LastAxis as LA,X30TwoOwners as LO
    Y=LA.FIXED[30];f0=LA.F[2].copy();r0=LA.registry
    if full16:
        from BigPrime import PrimeRegistry
        bank={str(c[0][0]):c for ln in (d/'X30CommonFactorChains.jsonl').read_bytes().splitlines() if isinstance((c:=json.loads(ln)),list)};rr=PrimeRegistry(bank);base=r0();rr0=lambda q:rr(q) if str(q) in bank else base(q)
        from math import prod
        assert all(sigma(V[2],j)==prod(f) if j in (16,18,22,24,28) else sigma(V[2],j)%prod(f)==0 for j,f in PLUS.items()) and all(rr0(q) for f in PLUS.values() for q in f)
        LA.F[2].update(PLUS);LA.registry=lambda:rr0
    LA.FIXED[30]=Y+(P,)
    try:
        if h==0:
            Z=sel or p0['remaining'];assert set(Z)<=set(p0['remaining']);return axis(2,Z,crt)
        assert h in p0['remaining'] and h in WR
        return nested(h,sel,crt)
    finally:LA.FIXED[30]=Y;LA.F[2].clear();LA.F[2].update(f0);LA.registry=r0

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('conditional',type=int);p.add_argument('sel',type=int,nargs='*');p.add_argument('--crt',action='store_true');p.add_argument('--check',action='store_true');p.add_argument('--full16',action='store_true');a=p.parse_args();z=run(a.conditional,a.sel,a.crt,a.full16)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X30CommonFactor{a.conditional}{"V16" if a.full16 else ""}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
