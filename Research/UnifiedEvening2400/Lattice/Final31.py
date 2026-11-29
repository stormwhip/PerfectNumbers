"""Close the exact double-positive external-price frontier with the 22 missing tables."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Root31 import F,L,B,C,BASE,table

def run():
    extra=[]; windows=0; valid=0
    for j in range(1,102):
        def price(i):
            m=31**i*3229**j;return L*(2*m-1)**10>2*B*m
        i=next(i for i in range(1,269) if price(i));valid+=269-i
        if i>=64 or j>=28 or any(i>=a and j>=b for a,b in F):continue
        extra.append((i,j));m=31**i*3229**j;M=412*m;r=1+412*(-2*pow(412,-1,m)%m)
        b=json.loads(gzip.decompress((BASE/f'P103_{i}_{j}.json.gz').read_bytes()));windows+=len(table(C,M,r,b))
    assert len(extra)==22 and valid==26190
    print('Final high vs. C baseline 25901: 26190 (+289), further windows',windows)
if __name__=='__main__':run()
