"""Discovery only: enhance four independent 19,276 paths without factoring CB.
Seed edges from frozen triage/canonical donor pools; optional read-only global
factor hints or PARI may accelerate search. Replay only needs the exact packet.
"""
import json,subprocess,sys,os,ast
from pathlib import Path
from functools import cache
from math import gcd
from Grow31 import FastForest,C,factors,B,H,O,sp,GP
AST=O.parent;T=1176672733
@cache
def bank(z,k):
    ds=sp.divisors(k);keys=[]
    for d in ds:
        if d==1:continue
        # bank stores prime index evaluations
        if sp.isprime(d):keys.append(f'{z} {d}')
    if not keys:return []
    proc=subprocess.run(['wsl','--exec','./Research/AstraFinalAfternoon2400/Overnight31Two/Qbank.bin','/home/storm/opn/'],input='\n'.join(keys)+'\n',text=True,capture_output=True,timeout=4)
    out=[]
    for line in proc.stdout.splitlines():
        if '=>' in line and 'MISS' not in line:out.extend(int(x) for x in line.split('=>')[1].split())
    return out

def grow(f):
    tri=json.loads((AST/'Overnight19276/Triage.json').read_bytes());c=tri['fibers'][str(f)];rows=[(19,276),(T,f)];s=C.State(rows);roots=list(map(int,c['roots']))+[int(a['f']) for a in c['unusable_factors'] if sp.isprime(int(a['f']))]; edges=[list(map(int,p)) for p in c['owners']];file=H/f'Tree276-{f}.json';d=json.loads(file.read_bytes()) if file.exists() else {'roots':roots,'owners':edges,'head':192};ff=FastForest(s,d['roots'],d['owners'],d['head'],record=True);seen=set()
    for i in range(200):
        v,m=ff.lower();d['floor']=len(str(v))-1;print(f,i,len(d['owners']),d['floor'],flush=True);file.write_text(json.dumps(d,separators=(',',':'))+'\n')
        if v>B:return
        new={}
        for z,h,n in ff.witness(m):
            if n<=1 or (z,n) in seen:continue
            seen.add((z,n));res=n;known=[]
            try:
                for x in bank(z,h+1):
                    if x>1 and res%x==0:
                        while res%x==0:res//=x
                        if sp.isprime(x):known.append(x)
            except (ValueError,subprocess.TimeoutExpired):pass
            for x in known+factors(res):
                if x not in ff.V and x not in s.rows and x not in s.bad and s.D%x:new[x]=z
        if not new:return
        for x,z in new.items():ff.add_owner(x,z);d['owners'].append([x,z])
if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for f in map(int,sys.argv[1:]):grow(f)
