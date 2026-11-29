"""Standalone terminal extension for s=721,722; plus first fixed depth by VerifyDeep.
For rigorous replay use Python by default; optional --openssl for exact native arithmetic.
"""
from pathlib import Path
from subprocess import run
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import argparse
import TwoLevels as z,DeepPrefix as d

def main():
    ap=argparse.ArgumentParser();ap.add_argument('s',type=int,choices=[721,722]);ap.add_argument('--openssl',action='store_true');ap.add_argument('--range-exe');a=ap.parse_args()
    if a.range_exe:
        v=run([str(Path(a.range_exe).resolve()),'3','857','10000000000'],text=True,check=True,capture_output=True)
        assert v.stdout.strip()=='PASS 3 857 10000000000 17140000000001 489876662'
    if a.openssl:
        from FastMod import pp
        def fp(x,e,n):return pow(x,e,n) if e.bit_length()<64 else pp(x,e,n)
        q=2*3**722-1
        for u in [2,5,7,13]:assert fp(u,q-1,q)==pow(u,q-1,q)
        d.pow=fp
    M,O,_,_=z.tree(30000);d.tariff=lambda:M
    s=a.s;R=2+1714*10**10
    outside=[v for v in range(680,857) if z.ext(min(z.lower_euler(3**v,1),z.lower_euler(3**v,2)),v,R,O)]
    assert outside==list(range(732,857))
    H=d.bound(s,R);assert H=={721:5792,722:19309233}[s]
    rows=d.scan(s,R,H)
    assert dict(rows)==({721:{'Fermat':101,'no-order':56,'subgroups':2},722:{'Fermat':340944,'no-order':197354,'subgroups':9627}}[s])
    print('CONDITIONAL ON RANGE 10000000000',s,R,H,rows,flush=True)
if __name__=='__main__':main()
