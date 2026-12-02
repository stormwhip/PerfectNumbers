"""Non-blind f24 replication: ignores the answer suffix. Requires gmpy2, sympy."""
import argparse, hashlib, json, math, subprocess, sys, time
from pathlib import Path
H=Path(__file__).resolve().parent;F=H.parent/'F24';sys.path[:0]=[str(H),str(F)]
import Run as R
import importlib.util
spec=importlib.util.spec_from_file_location('DecisionF24Scout',F/'Scout.py');S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
C=S.C
N=290; CAP=12.; HFULL=48; HPROBE=8

def val(st,rr,es,h,rec=False):
    f=C.Forest(st,rr,list(es.items()),h,record=rec);v,m=f.lower();return v,(list(f.witness(m)) if rec else None),m

def run(policy,hints=False):
    start=time.process_time();wall=time.perf_counter();cpu=lambda:time.process_time()-start
    # Only the prefix is permitted as a warm start. Do NOT mine the suffix
    # even for labels or edges. Candidate discovery consults only mainline.
    old=json.loads((F/'Seventh.json').read_bytes());edges=dict(old['proof']['owners'][:N]);rr=S.ROOT
    model=json.loads((H/'Training.json').read_bytes());fac=S.prepare();st=C.State(S.ROWS)
    hintdata=(F/'FactorHints.json').read_bytes() if hints else b'{}';bank=json.loads(hintdata)
    active=set(edges)|set(rr);b0,w,m=val(st,rr,edges,HFULL,True);assert len(str(b0))-1==2310
    # A uses the same exact minimizer and batch rule as the source scout.
    baseCPU=cpu();events=[];b=b0;best=b0;seen=set();halt=None;timed=False;extra=0.;iteration=0
    def elapsed():return cpu()+extra
    while elapsed()<CAP:
        iteration+=1
        byz={};obs=[];blocked=set(rr)|set(st.rows)|set(st.bad)|edges.keys()
        for z,e,n in w:
            if (z,e) in seen or not n:continue
            seen.add((z,e));qs={q for x in [int(n),*bank.get(str(n),[])] if int(n)%x==0 for q in fac(x)};lst=sorted({int(q) for q in qs if q not in blocked},reverse=True)
            if lst:byz[z]=[(q,z) for q in lst];obs.append([z,e,lst]);
        pairs=sorted({v for g in byz.values() for v in g},reverse=True);acts=[]
        for k,ar in [('batch',pairs),*[(f'owner-{z}',ar) for z,ar in byz.items()],*[(f'prime-{q}',[(q,z)]) for q,z in pairs[:2]]]:
            d={};
            for q,z in ar:d.setdefault(q,z)
            if d and not any(d==x[1] for x in acts):acts.append((k,d))
        if not acts:halt='no-new-witness-factors';break
        event=dict(round=iteration,seedFloor=len(str(b))-1,mark=m,witnessFactorChoices=obs,actions=[(k,len(v)) for k,v in acts],startCPU=elapsed(),trials=[]);events.append(event)
        def ft(d):return R.feat(st,('graft',0,rr,list(d.items())))
        rank=list(range(len(acts)));pvals={};pt={}
        if policy in 'BD':
            for i,(k,d) in enumerate(acts):
                if elapsed()>=CAP:break
                t=elapsed();y=val(st,rr,edges|d,HPROBE)[0];dt=elapsed()-t;pvals[i]=y;pt[i]=dt;event['trials'].append([k,len(str(y))-1,dt]);
            rank=sorted(pvals,key=lambda i:(-pvals[i],pt[i],i))
        if policy=='C':rank.sort(key=lambda i:-R.dot(model['w'],ft(acts[i][1])))
        if not rank or elapsed()>=CAP:timed=True;break
        i=rank[0];k,d=acts[i];event['selected']=k
        if policy=='D' and iteration>1:
            x=ft(d)+[(R.gap(b)-R.gap(pvals[i]))/1000,math.log(2)/5,.5,min(pt[i],1.)*10]
            if R.dot(model['v'],x)<model['cut']:halt='learnt-stop';break
        t=elapsed();y,wy,my=val(st,rr,edges|d,HFULL,True);dt=elapsed()-t
        event.update(fullCPU=dt,fullFloor=len(str(y))-1,improved=y>b,credit=False)
        if elapsed()>CAP:timed=True;break
        # The incumbent is monotone, the exploratory forest is not: the
        # published strong rule installs a complete batch even across a dip.
        edges.update(d);b=y;w=wy;m=my;best=max(best,b);seen.clear()
        if y>R.B:
            # Persist before verification; only isolated independent paired DP can credit it.
            cert=dict(roots=rr,owners=list((edges|d).items()),head=HFULL,floor=len(str(y))-1,method='forest');text=json.dumps(dict(proof=cert,ecpp=S.OLD['ecpp'],pocklington=S.OLD['pocklington']|{str(q):v for q,v in S.pock.items()}))+'\n';path=H/('Receipt-'+hashlib.sha256(text.encode()).hexdigest()[:16]+'.json');path.write_bytes(text.encode())
            out=subprocess.run([sys.executable,'-I','-B',__file__,'verify','--cert',str(path)],check=True,capture_output=True,text=True);extra+=float(out.stdout.strip().splitlines()[-1]);event['verifiedCPU']=extra
            halt='verified' if elapsed()<=CAP else 'verification-crossing';timed=elapsed()>CAP;event['credit']=not timed;break
        event['credit']=True
    timed|=elapsed()>=CAP
    rec=dict(policy=policy,budget=CAP,seedEdges=N,prefixHash=hashlib.sha256(json.dumps(old['proof']['owners'][:N],separators=(',',':')).encode()).hexdigest(),initialFloor=len(str(b0))-1,finalFloor=len(str(best))-1,baseCPU=baseCPU,cpu=elapsed(),wall=time.perf_counter()-wall,halt=halt,censored=timed,events=events)
    rec['hintHash']=hashlib.sha256(hintdata).hexdigest() if hints else None
    if halt in ('verified','verification-crossing'):rec['receiptSHA256']=hashlib.sha256(path.read_bytes()).hexdigest()
    (H/(('Hint' if hints else 'Follow')+policy+'.json')).write_text(json.dumps(rec,indent=1)+'\n');print(policy,rec['finalFloor'],rec['cpu'],halt,timed,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['A','B','C','D','verify']);p.add_argument('--cert',type=Path);p.add_argument('--hints',action='store_true');a=p.parse_args();assert __debug__
    if a.mode=='verify':
        x=json.loads(a.cert.read_bytes());S.V.enable_gmp();checker=S.V.Verify(x['pocklington'],x['ecpp']);assert checker.forest(S.ROWS,(),(),x['proof'])>S.V.B;print(time.process_time())
    else:run(a.mode,a.hints)
