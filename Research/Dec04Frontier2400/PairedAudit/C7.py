"""Independent exact CRT test of the integral 536 c7 gap, not of the whole cutoff."""
from pathlib import Path
import subprocess, tempfile, json
from math import prod,gcd
H=Path(__file__).resolve().parent
LO,HI=195032209867186527264,977476537315488130262
MOD=((538,29,71,197,211,239,379),(49,43,113,127,281,337),(421,449,463,491,547,617,631,659,673,701))
A,rem=divmod((31**269-1)//30,3229)
assert rem==0

def alphabet(p):
    if p==538:return [1] # prime divisors of Phi_269(31) (other than 269) are 1 mod 538
    powers={pow(u,7,p) for u in range(1,p) if gcd(u,p)==1}
    return [r for r in range(1,p) if gcd(r,p)==1 and A*pow(r,-1,p)%p in powers]

def run(exe,lo,hi,fs):
    a,b=(prod(p for p,_ in f) for f in fs[:2]);assert 0<=lo<=hi<a*b
    tokens=[a,b,pow(a,-1,b),*divmod(lo,a),*divmod(hi,a)]
    for group in fs:
        head=1;tokens.append(len(group))
        for p,rs in group:
            tokens.extend([p,pow(head,-1,p),len(rs),*rs]);head*=p
    raw=subprocess.check_output([exe],input=' '.join(map(str,tokens))+'\n',text=True)
    lines=raw.splitlines();tag,*stats=lines.pop().split();assert tag=='END'
    primary,sec,nx,ny=map(int,stats);survivors=[]
    for line in lines:
        tag,k,x=line.split();z=int(k)*a+int(x);assert tag=='N' and lo<=z<=hi and all(z%p in rs for f in fs for p,rs in f);survivors.append(z)
    assert sec==len(survivors)==len(set(survivors)) and (nx,ny)==tuple(prod(len(rs) for _,rs in f) for f in fs[:2])
    return primary,sorted(survivors),nx,ny

def main():
    with tempfile.TemporaryDirectory(dir=H) as tmp:
        exe=str(Path(tmp)/'join.exe');subprocess.run(['g++','-O3','-std=c++17','-Wall','-Wextra','-Werror',str(H/'Join.cpp'),'-o',exe],check=True)
        # Two resident moduli: deliberately force resident branch wrap; cover empty ranges and both endpoints.
        fs=[[(3,[0,2])],[(5,[0,3,4]),(7,[1,3,4])],[(11,[0,1,2,3,8])]]
        # In particular n=3 must survive: resident (3 mod 5,3 mod 7) maps to t=1 mod 35,
        # not zero. The former resident-wrap implementation loses this endpoint.
        for lo,hi in [(0,104),(0,0),(3,3),(102,104),(14,14),(4,15),(0,1)]:
            got,s,*_=run(exe,lo,hi,fs);raw=[z for z in range(lo,hi+1) if all(z%p in rs for f in fs[:2] for p,rs in f)]
            assert got==len(raw) and s==[z for z in raw if z%11 in fs[2][0][1]]
        fs=[[(p,alphabet(p)) for p in seq] for seq in MOD]
        count,s,nx,ny=run(exe,LO,HI,fs);assert not s,('inspect unresolved c7 outputs',s)
        print(json.dumps(dict(interval=[LO,HI],primary=count,secondary=s,x=nx,y=ny)))
if __name__=='__main__':main()
