"""Optional discovery only, produce Pocklington trees rechecked by offline PrimeProof."""
import argparse,json,sys
from pathlib import Path
from math import prod,gcd
from sympy import factorint,isprime
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from NetBudget import baseline_prime,sig

def main():
    p=argparse.ArgumentParser();p.add_argument('rows',nargs='+',help='r:h');p.add_argument('--limit',type=int,default=500000);a=p.parse_args()
    f=HERE/'PrimeProof.json';sf=HERE/'PrimeSources.json'
    cert=json.loads(f.read_bytes()) if f.exists() else {};sources={(r,h):set(v)for r,h,v in json.loads(sf.read_bytes())} if sf.exists() else {}
    def make(n):
        if baseline_prime(n) or str(n) in cert:return True
        if not isprime(n):return False
        fs=sorted([(int(p),int(e))for p,e in factorint(n-1,limit=a.limit).items()],reverse=True)
        rows=[];F=1
        for p,e in fs:
            if not make(p):continue
            base=next((t for t in range(2,100)if pow(t,n-1,n)==1 and gcd(pow(t,(n-1)//p,n)-1,n)==1),None)
            if base is None:continue
            rows.append((p,e,base));F*=p**e
            if F*F>n:cert[str(n)]=rows;return True
        return False
    for spec in a.rows:
        vs=list(map(int,spec.split(':')));r,h=vs[:2];z=sig(r,h)
        if vs[2:]: assert all(t>1 and z%t==0 for t in vs[2:])
        for t in (vs[2:] or factorint(z,limit=a.limit)):
            t=int(t)
            if t>Z0 and make(t):sources.setdefault((r,h),set()).add(t)
    f.write_text(json.dumps(cert,indent=1,sort_keys=True)+'\n',encoding='ascii',newline='\n');sf.write_text(json.dumps([[r,h,sorted(ss)]for (r,h),ss in sorted(sources.items())],indent=1)+'\n',encoding='ascii',newline='\n')
    print('hints',sum(map(len,sources.values())),'Pocklington nodes',len(cert))
Z0=150000
if __name__=='__main__':main()
