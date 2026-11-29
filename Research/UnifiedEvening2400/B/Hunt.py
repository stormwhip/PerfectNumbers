"""Optional larger discovery pass: exact witness cofactors, public hints + PARI ECM."""
from Grow19 import *
from concurrent.futures import ThreadPoolExecutor
import urllib.request,urllib.parse

def more(arg):
    z,h,c=arg
    if sp.isprime(c):return z,[c]
    from Bank import factors
    fac={q for q in factors(z,h) if c%q==0}
    if fac:return z,sorted(fac)
    for query in [f'({z}^{h+1}-1)/{z-1}',str(c)]:
        try:
            url='https://factordb.com/api?query='+urllib.parse.quote(query);d=json.load(urllib.request.urlopen(url,timeout=6)); fac.update(int(x) for x,e in d['factors'] if c%int(x)==0 and sp.isprime(int(x)))
        except Exception:pass
        if fac:break
    if not fac:
        cmd='default(parisizemax,500000000);\nprint(Vec(factor('+str(c)+')[,1]))\n';lim=30 if len(str(c))<105 else 15
        try:
            run=subprocess.run(['wsl','--exec','timeout',str(lim),'./Research/UnifiedEvening2400/B/Discovery/usr/bin/gp','-fq'],input=cmd,capture_output=True,text=True,timeout=lim+8,cwd=H.parents[2]);fac.update(int(x) for x in ast.literal_eval(run.stdout.strip()) if sp.isprime(int(x)))
        except Exception:pass
    return z,sorted(fac)

def main():
    row=int(sys.argv[1]);target=packet['branches'][row-1].copy();tr.clear();tr.update(target);P[:]=list(map(tuple,tr['prefix']));roots=json.loads((H/'ExtraRoots.json').read_bytes())[str(row)];tr['roots']=sorted(set(tr['roots']+roots));s=C.State(P);seen=set();head=192;sr=H/f'Seed{row}.json';extra=json.loads(sr.read_bytes())['add'] if sr.exists() else [];pool=ThreadPoolExecutor(max_workers=4)
    for step in range(150):
        r,e=graft(s,tr['owners']+extra); ff=FastForest(s,r,e,head,record=True);v,m=ff.lower(); print(row,'step',step,'floor',len(str(v))-1,'edges',len(extra),flush=True);sr.write_text(json.dumps({'roots':roots,'head':head,'add':extra,'floor':len(str(v))-1},separators=(',',':'))+'\n')
        if v>B:
            d={'0':{'add':extra,'head':head}}; (H/f'NineteenEdges{row}.json').write_text(json.dumps(d,separators=(',',':'))+'\n');needed=sorted({q for q in (roots+[q for q,z in extra]) if q>=2**64 and str(q) not in packet['ecpp']});(H/f'NineteenChains{row}.json').write_text(json.dumps(certify(needed),separators=(',',':'))+'\n');break
        todo=[t for t in ff.witness(m) if t[2]>2 and t not in seen];seen.update(todo); n=len(extra)
        for z,ls in pool.map(more,todo):
            for q in ls:
                if q not in ff.V and q not in s.rows and q>2:extra.append([q,z]);ff.V.add(q)
        if len(extra)==n:print('STALLED',todo,flush=True);break
if __name__=='__main__':main()
