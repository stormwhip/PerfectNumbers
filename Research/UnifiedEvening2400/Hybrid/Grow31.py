"""Optional witness-guided discovery on 31^2, not used by replay.
Reprice every modified candidate; a new edge is not a proof by itself.
"""
import json,sys,gzip,subprocess,ast,os
from math import prod,gcd
from pathlib import Path
from functools import cache
import sympy as sp
H=Path(__file__).resolve().parent;O=H.parents[1]/'AstraFinalAfternoon2400/Overnight31Two';ROOT=H.parents[2]
sys.path[:0]=[str(O),str(H.parents[1]/'Session20261126')];from FastForest import FastForest;from PivotCheck import C
GP=os.environ.get('PARI_GP','./Research/UnifiedEvening2400/B/Discovery/usr/bin/gp');B=10**2400
@cache
def factors(n):
    if n<=2:return []
    if sp.isprime(n):return [n]
    # Factoring is discovery only. Exact final ownership is validated on replay.
    cmd=f'print(Vec(factor({n}'+('' if n.bit_length()<190 else ',10^6')+')[,1]))\n'
    try:
        o=subprocess.run(['wsl','--exec',GP,'-fq'],input=cmd,text=True,capture_output=True,timeout=10);fs=ast.literal_eval(o.stdout.strip())
    except (ValueError,subprocess.TimeoutExpired,SyntaxError):fs=sp.factorint(n,limit=5000)
    return [int(q) for q in fs if q>2 and n%q==0 and sp.isprime(q)]

def grow(h):
    base=json.loads((O/'Work'/f'Best{h}.json').read_bytes());roots=base['roots'];edges=base['owners'];s=C.State([(31,2),(331,h)]);head=max(192,base['head']);out=H/f'Grow{h}.json';d=json.loads(out.read_bytes()) if out.exists() else {'add':[],'roots':roots,'head':head};roots=d['roots'];head=d['head'];used=set();ff=FastForest(s,roots,edges+d['add'],head,record=True)
    for step in range(140):
        v,m=ff.lower();print(h,step,len(str(v))-1,len(d['add']),flush=True)
        d['floor']=len(str(v))-1;out.write_text(json.dumps(d,separators=(',',':'))+'\n')
        if v>B:return True
        try:wit=list(ff.witness(m))
        except (TypeError,KeyError):return False
        adds={}
        for z,f,c in wit:
            if c<=2 or (z,c) in used:continue
            used.add((z,c))
            for q in factors(c):
                if q not in ff.V and q not in s.rows and q not in s.bad and s.D%q:adds[q]=z
        if not adds:return False
        for q,z in adds.items():ff.add_owner(q,z);d['add'].append([q,z])
    return False
if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for h in map(int,sys.argv[1:]):grow(h)
