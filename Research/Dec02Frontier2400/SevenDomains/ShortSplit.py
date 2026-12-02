"""Exhaustive nested split on one mandatory root, discoveries sealed as exact forest leaves."""
import argparse,sys,json
from datetime import datetime,timedelta,timezone
from pathlib import Path
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DomainCore import HERE,B,State,Fact,first_over,prime64,sieve,val,floor10,parent_rows,must
from ForestCore import ban_extras,make_checker,score,validate,transplant
from VerifyCompact import data,prices
from VerifyBatch import CANDIDATES,load,save,scoped,donor_sets


def split(st,r,root_pool):
    must(not st.conflict and st.D%r==0 and r not in st.rows,'split root')
    m=val(st.D,r); A=st.X*st.D//r**m; tail=first_over(r,B//A,m)
    branches={}; lost={}
    for h in range(m,tail):
        if h%2 and (st.fixed_euler or r%4!=1 or h%4!=1): lost[h]='Euler'; continue
        if not st.good(r,h): lost[h]='capacity/ban'; continue
        fs=State(list(st.rows.items())+[(r,h)],st.ban)
        if fs.conflict: lost[h]='fixed conflict'; continue
        if fs.X*fs.D>B: lost[h]='raw size'; continue
        fo,_=root_pool.split(fs.D)
        vv=prices(fs,fo)
        if vv>B: lost[h]='compact'; continue
        branches[h]=fs
    return tail,lost,branches


def sources(names):
    bank=set(); ch={}; es=[]
    for nm in names:
        p=HERE/nm
        if not p.exists(): continue
        k=load(p); ch.update(k.get('ecpp',{})); bank.update(k.get('primes',[])); bank.update(map(int,k.get('ecpp',{})))
        es.extend(tuple(e) for e in k.get('owners',[]))
        for row in k.get('shared',[]):
            bank.update(row['roots']); es.extend(tuple(e) for e in row['edges'])
    return bank,ch,list(dict.fromkeys(es))


def discover(a,domains):
    to=min(datetime.now(timezone.utc)+timedelta(seconds=a.seconds),datetime.fromisoformat('2026-12-02T07:00:00+08:00'))
    def ok(): return datetime.now(timezone.utc)<to
    donor,_,D0,ec,_=donor_sets(); bank={x for x in D0 if x<2**64 and prime64(x)}|set(map(int,ec))
    ext,cex,ex=sources(a.bank); bank.update(ext); ec.update(cex)
    proof=make_checker(ec)
    @cache
    def ck(x):
        try: return proof(x)
        except (ValueError,TypeError,IndexError,KeyError): return False
    small=set(sieve(a.limit)); deterministic={x for x in bank if x<2**64 and ck(x)}|small
    F=Fact(deterministic); G=Fact(deterministic|set(map(int,ec)))
    es=list(dict.fromkeys(ex+donor)); ranks=[]; PACK={'records':[],'ecpp':{},'primes':[],'sieve':a.limit}
    for item in a.cells:
        if not ok(): break
        t,h=tuple(item.split('|')); h=int(h); d=domains[t]; rows=parent_rows(t)+[(d['pivot'],h)]; st0=State(rows)
        must(h in d['ordinary']+d['Euler'],'split cell outside full domain')
        wit=sorted(p for p in F.split(st0.D)[0] if p<10000)
        bans=ban_extras(rows,wit,CANDIDATES)
        if bans is None: continue
        st=State(rows,(19,5,*bans)); df,_=G.split(st.D)
        candidates=[]
        for r in sorted(df,reverse=True)[:10]:
            if not ok() or not ck(r): continue
            tail,reject,kids=split(st,r,F)
            candidates.append((len(kids),r,tail,reject,kids))
        for n,r,tail,reject,kids in sorted(candidates,key=lambda z:z[:2])[:a.ss]:
            if not ok(): break
            print('split',t,h,'pivot',r,'tail',tail,'kids',list(kids),flush=True)
            widths=[]; children={}; used=set(wit+[r]); failures=[]
            for k,x in kids.items():
                if not ok(): break
                rb=list(x.rows.items()); bf,_=G.split(x.D)
                wt=sorted(p for p in bf if p<10000 and p<2**64 and ck(p))
                extra=ban_extras(rb,wt,CANDIDATES)
                if extra is None:
                    children[str(k)]={'abundance':True,'witness':wt}
                    used.update(wt)
                    continue
                st2=State(rb,tuple(dict.fromkeys((*x.ban,*extra))))
                rs=sorted(p for p in bf if p not in st2.ban and ck(p)); rr,edges=transplant(st2,rs,es,maxdepth=a.depth or None)
                v,act=score(st2,rr,edges,a.head,trace=True); floor=floor10(v)
                widths.append(floor)
                if v>B:
                    rs2,edges2=transplant(st2,rr,[edge for edge in edges if tuple(edge) in act and all(ck(p) for p in edge)])
                    v2=score(st2,rs2,edges2,a.head)
                    if v2>B:
                        validate(st2,rs2,edges2,a.head,ck); used.update(rs2+wt+[p for p,_ in edges2]); children[str(k)]=dict(roots=rs2,edges=edges2,head=a.head,witness=wt,floor=floor10(v2)); continue
                failures.append((k,floor))
            print('split result',t,h,r,'success',len(children),'/',len(kids),'failures',failures,flush=True)
            ranks.append([t,h,r,tail,sorted(set(kids)-set(map(int,children))),failures]); scoped(a.name+'.ranks.json').write_text(json.dumps(ranks),encoding='utf-8')
            if len(children)!=len(kids) and not a.partial: continue
            # The compact proof must carry the same validated divisor pool, not discovery's graph.
            exact_used={p for k,why in reject.items() if why=='compact' for p in F.split(State(rows+[(r,k)],st.ban).D)[0]}|set(wit)
            # Additional factors from other records might refine arithmetic on
            # earlier targets, so independently replay each pack before use.
            PACK['primes']=sorted(set(PACK['primes'])|(exact_used-small))
            PACK['ecpp'].update({str(p):ec[str(p)] for p in used if p>=2**64})
            PACK['records'].append(dict(tag=t,h=h,pivot=r,tail=tail,witness=wit,kids=children,primes=sorted(exact_used-small)))
            save(scoped(a.name),PACK); print('SEALED',t,h,'split',r,'finite unresolved',sorted(set(kids)-set(map(int,children))),flush=True); break
    if not PACK['records']: save(scoped(a.name),PACK)


def replay(path,domains):
    pack=load(path); ck=make_checker(pack['ecpp']); ps=pack['primes']; small=sieve(pack['sieve'])
    must(all(prime64(p) for p in set(ps)|set(small)),'undemonstrated compact split factor')
    F=Fact(set(ps)|set(small)); seen=set(); complete=set()
    for rec in pack['records']:
        t,h,r=rec['tag'],rec['h'],rec['pivot']; p=domains[t]
        must((t,h) not in seen and h in p['ordinary']+p['Euler'] and ck(r),'nested scope/primality',t,h,r)
        seen.add((t,h)); rows=parent_rows(t)+[(p['pivot'],h)]
        w=rec['witness']; must(all(prime64(x) for x in w),'nested abundance witness')
        bans=ban_extras(rows,w,CANDIDATES); must(bans is not None,'nested parent abundance')
        rps=set(rec.get('primes',ps)); must(rps<=set(ps),'unproved per-target factor')
        st=State(rows,(19,5,*bans)); local=Fact(rps|set(small)); tail,lost,kids=split(st,r,local)
        must(tail==rec['tail'],'tail mismatch',t,h)
        closed=set(); abundance=0; support=0
        for i,tree in rec['kids'].items():
            k=int(i); must(k in kids and k not in closed,'nested child outside canonical branch',t,h,k)
            closed.add(k); branch=kids[k]; rr=list(branch.rows.items())
            if 'support' in tree:
                from SupportSplit import replay_record
                sup=tree['support']; must(sup['tag']==t and sup['h']==h and sup['child']==[r,k],'support leaf scope')
                must(replay_record(sup,rr),'incomplete nested support partition')
                support+=1
                continue
            wt=tree['witness']; must(len(wt)==len(set(wt)) and all(ck(x) for x in wt),'child abundance witness')
            ex=ban_extras(rr,wt,CANDIDATES)
            if tree.get('abundance'):
                must(ex is None and set(tree)=={'abundance','witness'},'noncontradictory abundance leaf')
                abundance+=1
                continue
            must(ex is not None,'nested child abundance')
            branch=State(rr,tuple(dict.fromkeys((*branch.ban,*ex))))
            rs,es,hd=tree['roots'],tree['edges'],tree['head']
            if tree.get('standalone_base'):
                ex=ban_extras(rr,wt,CANDIDATES); must(ex is not None,'nested child abundance')
                branch=State(rr,(19,5,*ex))
            validate(branch,rs,es,hd,ck); lb=score(branch,rs,es,hd)
            must(lb>B and floor10(lb)==tree['floor'],'non-strict nested forest',t,h,k)
        left=set(kids)-closed
        if not left: complete.add((t,h))
        print('PASS nested',t,h,'pivot',r,'tail',tail,'arithmetic',len(lost),'forest',len(closed)-abundance-support,'abundance leaves',abundance,'support leaves',support,'remaining',sorted(left),flush=True)
    return complete


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--cells',nargs='+',default=());p.add_argument('--name',default='NestedShortRaw.json.gz')
    p.add_argument('--bank',nargs='*',default=('DeepGrowRaw.json.gz','DeepGrowSecond.json.gz','DeepGrowSecond.json.gz.primes.gz','Close66Raw.json.gz.primes.gz','ShortPrimeBank.json.gz','AtomPrimeBank.json.gz'))
    p.add_argument('--seconds',type=int,default=4200); p.add_argument('--limit',type=int,default=50_000); p.add_argument('--ss',type=int,default=2)
    p.add_argument('--head',type=int,default=96); p.add_argument('--depth',type=int,default=10)
    p.add_argument('--partial',action='store_true'); p.add_argument('--verify',action='store_true')
    a=p.parse_args()
    if a.verify: replay(scoped(a.name),data())
    else: discover(a,data())

if __name__=='__main__': main()
