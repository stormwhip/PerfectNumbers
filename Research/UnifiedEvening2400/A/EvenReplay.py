"""Accept optional Euler in a general root-19 frontier; all subdomains exhaustive."""
from functools import cache
from pathlib import Path
import sys,json,math,gzip
here=Path(__file__).resolve().parent;R=here.parents[1];sys.path.insert(0,str(R/'Nov25/Compose'));import Compose as C
sys.path.insert(0,str(R/'Session20261126'));from PivotCheck import exact_leaf,floor10
B=10**2400
def run():
    assert __debug__;pk=json.loads(gzip.decompress((here/'PackedEven432.json.gz').read_bytes()));assert set(pk['nodes'])=={'6','12','14','16'}
    @cache
    def prime(p):
        n=p
        if n>=2**64:
            for s in pk['certs'][str(p)]:assert s[0]==n;n=C.pc.level(*s)
        assert C.pc.prime64(n);return True
    used=set();out={}
    def walk(pref,node,ls):
        key=node['tree'];used.add(key);tr=pk['trees'][key];assert list(map(tuple,tr['prefix']))==pref and all(prime(z) for z,h in pref);s=C.State(pref);assert not s.conflict;r=tr['roots'];e=tr['edges'];n=tr['head'];C.validate_forest(s,r,e,n,prime);a=C.Forest(s,r,e,n).lower()[0];b=exact_leaf(pref,r,e,n);assert a==b and floor10(a)==tr['floor']
        if a>B:return
        if 'p' not in node:ls.append(pref[2:]);return
        p=node['p'];assert prime(p) and p not in s.rows and s.D%p==0;c=C.valuation(s.D,p);k=c;cases={}
        while s.base*p**(k-c)<=B:
            if k%2==0 or (not s.fixed_euler and k%4==p%4==1):
                pf=pref+[(p,k)];ss=C.State(pf);A=math.prod(C.sigma(z,h) for z,h in pf)
                if not ss.conflict and ss.base<=B and A<=2*ss.X:cases[str(k)]=pf
            k+=1
        assert set(cases)==set(node['cases']);
        for k,pf in cases.items():walk(pf,node['cases'][k],ls)
    for f in (6,12,14,16):
        out[str(f)]=[];walk([(19,432),(11842464881317660217,f)],pk['nodes'][str(f)],out[str(f)])
    assert used==set(pk['trees']);return out
if __name__=='__main__':print(json.dumps(run(),separators=(',',':')))
