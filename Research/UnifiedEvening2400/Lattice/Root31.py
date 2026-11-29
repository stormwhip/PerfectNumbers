"""Regenerate mixed frontier; only existing strict historical cap used on j>=28."""
from pathlib import Path
import sys,json,gzip
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SmallRoots import BASE,table
A=(31**269-1)//(30*3229); C=(3229**103-1)//3228;L=31**268*3229**102*A*C;B=10**2400
F=[(next(i for i in range(269) if (412*31**i*3229**j)**7>C**2),j) for j in range(28)]

def run():
    assert __debug__
    cells=[]
    for ell,i,j in [(103,i,j) for i,j in F]+[(103,64,0),(103,66,0),(103,69,0)]+[(269,0,j) for j in (30,31,32,33)]:
        z={103:C,269:A}[ell];m=31**i*3229**j;k=4*ell;M=k*m;r=1+k*(-2*pow(k,-1,m)%m)
        book=json.loads(gzip.decompress((BASE/f'P{ell}_{i}_{j}.json.gz').read_bytes()));cells+=table(z,M,r,book)
    n=[0,0,0]; ext=[0,0,0];pos=0;seen=set()
    for i in range(269):
        for j in range(102):
            m=31**i*3229**j;Q=2*m-1;cat=0 if i*j else 1 if i else 2
            if not (i or j>=30):continue
            if not (i>=64 or j>=28 or any(i>=a and j>=b for a,b in F)):continue
            ext[cat]+=1
            over=L*Q**10>2*B*m if i*j else (L*Q**9>B and L*Q**10>2*B*m*(Q**2+Q+1))
            n[cat]+=over
    print('31',len(cells),'windows, ext',ext,'high excluded',n);return n
if __name__=='__main__':run()
