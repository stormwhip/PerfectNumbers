"""Rebuild the exact prefix after two axes; split a third large root for h=12."""
import json,sys
from pathlib import Path
from math import prod
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent));import Exact as E
C=E.C;B=E.B

def unpack(rr):return [i for a,b,d in rr for i in range(a,b+1,d)]
def members(rec):return [(i,j) for g in rec['complement_groups'] for i in unpack(g['first']) for j in unpack(g['second'])]

def reconstruct(h,b,axes,ks,s0,roots,o,t):
    present,bad=E.BRANCHES[b]; fixed=[(7,18),(E.P,h),*zip(axes,ks)]
    if sum(i%2 for q,i in fixed)>1:return None
    s=C.State(fixed,present=present,absent=bad)
    if s.conflict or s.base>B or prod(C.sigma(z,f) for z,f in fixed)>2*s.X:return None
    universe=set(roots)|{q for q,z in o}
    K=sorted(z for z in universe if z not in axes and (s.D%z==0 or z in present)); seen=set(K);edges=[]
    for q,z in o:
        if z in seen and q not in seen and q not in axes:seen.add(q);edges.append((q,z))
    # donor edges were already ordered parent before child by setup().
    C.validate_forest(s,K,edges,t,E.prime)
    if C.Forest(s,K,edges,t).lower()[0]>B:return None
    return s,K,edges,t

def main():
    cert=json.loads((E.HERE/'Certificate.json').read_bytes());result={}
    for h in (12,6):
        result[h]={}
        for b,first in cert[str(h)].items():
            s,k,o,t,axes=E.setup(h,b); third=sorted([int(z) for z,c in E.frozen[str(h)]['factors']],reverse=True)[2]; out=[]
            for i,j in members(first):
                snap=reconstruct(h,b,axes,[i,j],s,k,o,t)
                if snap is None:continue
                if h==12:
                    ss,kk,oo,tt=snap;res,tabs=E.restricted(ss,kk,oo,tt,[third]); thirdset=[]
                    for l,(a,f) in tabs[0].items():
                        if min(res[0]*f,res[1]*a)>B:continue
                        if reconstruct(h,b,[*axes,third],[i,j,l],s,k,o,t):thirdset.append(l)
                    if thirdset:out.append([i,j,E.pack(thirdset)])
                else:out.append([i,j])
            result[h][b]=out;print('REFINE',h,b,len(out),'/',len(members(first)),flush=True)
        (E.HERE/'Prefix.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':main()
