"""Rebuild the genuine f2.h10/P=2 frontier with the unmodified stock verifier."""
from pathlib import Path
import gzip,json,runpy
from hashlib import sha256
D=Path(__file__).resolve().parent; H=D.parent; M=runpy.run_path(str(H/'F2H10/Check.py')); V=M['STOCK']; P=M['P']; Q=218264004720660485654257
regs=[H/'Registry.json',*(H/'F2H10').glob('*Registry.json'),D/'Registry.json']; R=[M['load_registry'](p) for p in regs]; reg=lambda p:any(r(p) for r in R)
seed=M['SEED'](2,10)+f'exact {P} 2\n'; last=seed+f'exact {Q} 2\nban 5\n'; B,s=V._seed(last,reg)
def check():
    assert __debug__; raw=gzip.decompress((D/'Prefix.tree.gz').read_bytes()); seen=[]; r=V.verify_summary(seed,raw.decode('ascii'),registry=reg,collect_open=False,open_selector=lambda i,d,st:seen.append((i,d,st))); assert seen==[(79142,2,s)]; assert not r.proved and r.open_leaves==1
    print(json.dumps(dict(status='OPEN',key=[19,30],first=2,second=10,pivot=P,exponent=2,remaining_line=79142,depth=2,closed=r.closed_leaves,sha256=sha256(raw).hexdigest())),flush=True)
def complete():
    assert __debug__
    donors=(25770158115487210153,616205968976581078213579273)
    assert Q**2+Q+1==3*donors[0]*donors[1] and all(reg(q) for q in donors)
    b=gzip.decompress((D/'H2.tree.gz').read_bytes()); digest=sha256(b).hexdigest()
    assert digest=='9e87426c76a059e790dfcbaa12f88ea3aeffa54291c26b629739d36b444d1caa'
    r=V.verify_summary(seed,b.decode('ascii'),registry=reg,collect_open=False)
    assert (r.proved,r.closed_leaves,r.open_leaves)==(True,37744,0)
    old=M['verify'](); assert old['remaining']==[2] and set(old['closed'])==set(range(4,33,2))
    print(json.dumps(dict(status='PROVED',key=[19,30],kind='EXACT_SECOND',first=2,second=10,closed_pivot_exponents=sorted(old['closed']+[2]),new_native_leaves=r.closed_leaves,open=0,bare_tail=old['bare_tail'],sha256=digest)),flush=True)
if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--prefix']:check()
    elif len(sys.argv)==1:complete()
    else:raise SystemExit('usage: Check.py [--prefix]')
