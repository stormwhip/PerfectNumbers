from Nineteen import *
from FastForest import FastForest
from Discover18 import certify
import sympy as sp, subprocess, ast
from math import gcd

def extend():
    row=int(sys.argv[1]) if len(sys.argv)>1 else 5
    if row!=5:
        tr.clear();tr.update(packet['branches'][row-1]);P[:]=list(map(tuple,tr['prefix']))
    exroots=json.loads((H/'ExtraRoots.json').read_bytes()).get(str(row),[]) if (H/'ExtraRoots.json').exists() else []; tr['roots']=sorted(set(tr['roots']+exroots))
    suff='' if row==5 else str(row)
    allrec={}; facts={}
    for f in ([0,2,4,6,8,10,12,16] if row==5 else [0]):
        s=C.State(P+([(629311,f)] if f else []));extra=[];applied=set();head=192
        seed=H/f'Seed{row}.json'
        if row!=5 and seed.exists(): extra=json.loads(seed.read_bytes())['add']
        for step in range(120):
            roots,owners=graft(s,tr['owners']+extra); ff=FastForest(s,roots,owners,head,record=True);v,m=ff.lower();print('f',f,'step',step,'floor',len(str(v))-1,flush=True)
            if row!=5 and (step%5==0 or v>B): (H/f'Seed{row}.json').write_text(json.dumps({'add':extra,'head':head,'roots':exroots,'floor':len(str(v))-1},separators=(',',':'))+'\n')
            if v>B:
                allrec[str(f)]={'add':extra,'head':head};break
            hits=0
            for z,h,c in list(ff.witness(m)):
                if c<3 or (z,c) in applied:continue
                applied.add((z,c))
                if c not in facts:
                    if sp.isprime(c):facts[c]=[c]
                    else:
                        cmd=f'default(parisizemax,1000000000);\nprint(Vec(factor({c}'+('' if len(str(c))<66 else ',10^7')+')[,1]))\n'
                        try:
                            result=subprocess.run(['wsl','--exec','./Research/UnifiedEvening2400/B/Discovery/usr/bin/gp','-fq'],input=cmd,capture_output=True,text=True,timeout=50,cwd=H.parents[2]); facts[c]=ast.literal_eval(result.stdout.strip())
                        except (subprocess.TimeoutExpired,ValueError,SyntaxError):facts[c]=list(sp.factorint(c,limit=10000))
                for q in facts[c]:
                    if q not in ff.V and q not in s.rows and q>2 and sp.isprime(q):extra.append([int(q),z]); ff.V.add(q);hits+=1
            if not hits:break
        if str(f) in allrec:
            (H/('NineteenEdges'+suff+'.json')).write_text(json.dumps(allrec,separators=(',',':'))+'\n');
            if f==0:break
    large=sorted({q for d in allrec.values() for q,z in d['add'] if q>=2**64 and str(q) not in packet['ecpp']});print('new primes',len(large),flush=True); (H/('NineteenChains'+suff+'.json')).write_text(json.dumps(certify(large),separators=(',',':'))+'\n')
if __name__=='__main__':extend()
