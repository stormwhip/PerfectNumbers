"""Independent binder for A's new tree, explicitly starting at the canonical seed, no producer imports."""
from pathlib import Path
import gzip,json,hashlib,sys
from math import prod
H=Path(__file__).resolve().parent;ROOT=H.parent/'Root1930';F=ROOT/'F2H10';D=ROOT/'Paired';R=H.parents[1];sys.path[:0]=[str(H),str(R/'ProofTreeV22')]
from BigPrime import load_registry
from Verify import verify_summary
from Domains import T,S,split, r19

def verify():
    assert __debug__;regs=[load_registry(p) for p in (ROOT/'Registry.json',*sorted(F.glob('*Registry.json')),D/'Registry.json')];prime=lambda p:any(check(p) for check in regs)
    Q=218264004720660485654257;p=467187333647
    assert all(prime(u) for u in (T,S[2],p,Q,25770158115487210153,616205968976581078213579273));assert Q**2+Q+1==3*25770158115487210153*616205968976581078213579273
    rows=[(19,30),(T,2),(S[2],10)];dom,tail=split(rows,p);assert tail==68 and dom==list(range(2,33,2))
    raw=gzip.decompress((D/'H2.tree.gz').read_bytes());seed='V22SEED1\nbound 2400\n'+''.join(f'exact {u} {a}\n' for u,a in [*rows,(p,2)])
    # No ban 5, owner or Euler designation is carried into the root of this proof.
    report=verify_summary(seed,raw.decode('ascii'),registry=prime,collect_open=False);assert report.proved and report.open_leaves==0
    left=r19()['open_second'];left[2].remove(10);assert len(dom)==16 and sum(map(len,left.values()))==117 and all(left.values())
    other=(ROOT/'LeadCells/F18_100.v22').read_text(encoding='ascii');other_seed=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 18\nexact {S[18]} 100\n'
    check=verify_summary(other_seed,other,registry=prime,collect_open=False);assert check.proved and check.open_leaves==0 and check.closed_leaves==34
    left[18].remove(100)
    reg=load_registry(ROOT/'LeadCells/Extra.json')
    for f,h,leaves in ((18,37,4318),(18,84,4),(1,40,1),(12,46,265)):
        proof=gzip.decompress((ROOT/f'LeadCells/F{f}_{h}.tree.gz').read_bytes()).decode('ascii')
        scoped=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} {f}\nexact {S[f]} {h}\n'
        out=verify_summary(scoped,proof,registry=lambda u:reg(u) or prime(u),collect_open=False);assert out.proved and out.open_leaves==0 and out.closed_leaves==leaves;left[f].remove(h)
    assert sum(map(len,left.values()))==112
    return dict(closed=report.closed_leaves,open=report.open_leaves,tree_sha256=hashlib.sha256(raw).hexdigest(),scope=[19,30,2,10,p,2],lead_f18h100=check.closed_leaves,open_second=left)
if __name__=='__main__':print(json.dumps(verify()))
