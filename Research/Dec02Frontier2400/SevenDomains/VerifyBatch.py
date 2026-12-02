"""Cold stdlib proof replay; discovery transfers shared forests and adds exact factors."""
import argparse, gzip, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from datetime import datetime, timedelta, timezone
from functools import cache
from DomainCore import HERE, RES, B, State, Fact, floor10, input_tags, parent_rows, sieve, prime64, must
from ForestCore import make_checker, score, validate, ban_extras, transplant

RESEARCH = RES.parents[2]
CANDIDATES = tuple(p for p in sieve(100) if p not in (5,19))


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)


def save(path,d):
    data=gzip.compress(json.dumps(d,separators=(',',':')).encode(),mtime=0)
    temp=path.with_suffix('.tmp'); temp.write_bytes(data); temp.replace(path)


def scoped(name):
    must(Path(name).name==name,'scoped output name')
    return HERE/name


def data():
    from hashlib import sha256
    path=HERE/'Domains.json'
    must(sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='46411fc32a9368db0b872e52a0a05d0ff9427ca42bda9bda984ee67a5dceb176','domain package hash mismatch')
    d=load(path)['records']
    must(set(d)==set(input_tags()),'certificate scope')
    return d


def donor_sets():
    """Load reachability hints, not claims; filter to independently certifiable factors."""
    paths = []
    patterns = {
        'AstraFinalAfternoon2400/Seven':['Forest12*.json.gz'],
        'UnifiedEvening2400/B':['Seven-12-*.json.gz','Tail7-*.json.gz','*Chains.json'],
        'Conserved2400/E':['*Chains.json','Growth-*.json','Aug/Growth-*.json'],
        'GeminiMorning2400/Key7x12/Certs':['*.json'],
        'FlashOvernight2400/712/certs':['*.json'],
        'DualKeyBreakthrough2400/A/Next712':['*.json'],
        'ClaudeOpus2400/Key712/Certs':['*.json'],
        'GeminiAppRevision20261201':['Certificates.json'],
    }
    for folder,globs in patterns.items():
        for g in globs:
            paths.extend(sorted((RESEARCH/folder).glob(g)))
    BANK={}; universal={}; donors=[]; roots=set()
    def walk(obj):
        if isinstance(obj,dict):
            for k,v in obj.items():
                if not isinstance(v,list):
                    walk(v)
                elif k in ('edges','owners','extra','added','change','aux_owners','base_edges'):
                    for row in v:
                        if len(row)==2 and all(isinstance(x,(int,str)) and str(x).isdecimal() for x in row):
                            p,q=map(int,row)
                            if p>2 and q>2: universal.setdefault((p,q),None)
                elif k in ('roots','aux_roots','primes'):
                    roots.update(int(p) for p in v if isinstance(p,(str,int)) and str(p).isdecimal() and int(p)>2)
                elif k=='records' or (v and isinstance(v[0],dict)):
                    for item in v: walk(item)
            for bname in ('ecpp','ec'):
                bb=obj.get(bname)
                if isinstance(bb,dict):
                    BANK.update({k:v for k,v in bb.items() if k.isdecimal() and isinstance(v,list) and v and isinstance(v[0],list) and str(v[0][0])==k})
            if obj.get('type')=='forest' and 'owners' in obj and 'roots' in obj:
                donors.append((obj['roots'],[tuple(x) for x in obj['owners']]))
        elif isinstance(obj,list):
            for x in obj: walk(x)
    for path in paths:
        d=load(path)
        if isinstance(d,dict):
            BANK.update({k:v for k,v in d.items() if k.isdecimal() and isinstance(v,list) and v and isinstance(v[0],list) and str(v[0][0])==k})
        walk(d)
    ck=make_checker(BANK)
    @cache
    def usable(n):
        try: return ck(n)
        except (TypeError,IndexError,KeyError,ValueError): return False
    def eligible(n):
        return prime64(n) if n<2**64 else str(n) in BANK
    # Prime proofs deferred to low subset actually accepted; no factor inference from hints.
    e=[(p,q) for p,q in universal if eligible(p) and eligible(q)]
    known={p for item in e for p in item}|{int(p) for p in BANK}|{p for p in roots if eligible(p)}
    print('donors',len(donors),'edges',len(e),'hints',len(known),'chains',len(BANK),flush=True)
    return e, donors, known, BANK, usable


def replay(file, domain, target_filter=None):
    d=load(file); ck=make_checker(d['ecpp']); used=set(); closed={}
    def proven(p):
        if p>=2**64: used.add(str(p))
        return ck(p)
    for s in d['shared']:
        witness=s['witness']; roots=s['roots']; edges=s['edges']; head=s['head']
        must(len({tuple(t) for t in s['targets']})==len(s['targets']),'duplicate target under template')
        for tag,h,expected in s['targets']:
            if target_filter is not None and tag!=target_filter: continue
            key=(tag,h); must(key not in closed,'duplicate closed cell',key)
            rec=domain[tag]
            must(h in rec['ordinary'] or h in rec['Euler'],'outside admissible domain',key)
            rows=parent_rows(tag)+[(rec['pivot'],h)]
            wt=[p for p in witness if p not in dict(rows) and State(rows).D%p==0]
            must(all(proven(p) for p in wt),'abundancy witness prime',key)
            ex=ban_extras(rows,wt,CANDIDATES)
            must(ex is not None,'unrecorded abundance exclusion',key)
            st=State(rows,(19,5,*ex))
            r,e=transplant(st,roots,edges)
            validate(st,r,e,head,proven)
            v=score(st,r,e,head)
            must(v>B and floor10(v)==expected,'non-strict or mismatched bound',key, floor10(v))
            closed[key]=expected
    if target_filter is None:
        must(used==set(d['ecpp']),'unused ECPP chain',used^set(d['ecpp']))
    print('PASS',file.name,'templates',len(d['shared']),'new cells',len(closed),'parents covered',len({t for t,_ in closed}),'strict range',sorted(set(closed.values())),flush=True)
    return closed


def discover(args, domain):
    cutoff=min(datetime.now(timezone.utc)+timedelta(seconds=args.seconds),datetime.fromisoformat('2026-12-02T07:10:00+08:00'))
    def expired(): return datetime.now(timezone.utc)>=cutoff
    e,ds,bank,chains,ck=donor_sets()
    bonus=[]
    for name in args.prime_bank:
        x=load(scoped(name)); chans=x.get('ecpp',{}); check_new=make_checker(chans)
        subjects=set(x.get('primes',()))|set(map(int,chans))
        must(all(check_new(p) for p in subjects),'external bank failed independent prime replay',name)
        chains.update(chans); bank.update(subjects); bonus.extend(subjects)
    if bonus:
        old_ck=ck; proven_extra=frozenset(bonus)
        ck=lambda p: p in proven_extra or old_ck(p)
    small=set(sieve(args.limit))
    wit=tuple(sorted(p for p in small|bank if p<10000 and prime64(p)))
    F=Fact(small|bank)
    G=Fact(small|{p for p in bank if p<2**64})
    omit=set()
    for name in args.omit:
        src=load(scoped(name))
        if 'wins' in src: omit.update((t,h) for t,h,_ in src['wins'])
        else: omit.update((t,h) for rec in src['shared'] for t,h,_ in rec['targets'])
    jobs=[(tag,h) for tag,r in domain.items() for h in r['ordinary']+r['Euler'] if (tag,h) not in omit and (not args.parent or tag in args.parent)]
    # Whole shared exponent groups stay in a single worker; largest exponents first.
    jobs.sort(key=lambda x:(domain[x[0]]['pivot'],x[1],x[0]))
    from itertools import groupby
    groups=[list(items) for _,items in groupby(jobs,lambda x:(domain[x[0]]['pivot'],x[1]))]
    prior={}
    if args.prior:
        prior={(t,h):v for t,h,v in load(scoped(args.prior))}
    groups.sort(key=lambda g:(-max(prior.get(k,0) for k in g),-max((r:=State(parent_rows(t)+[(domain[t]['pivot'],h)] )).X.bit_length()+r.D.bit_length() for t,h in g)))
    used_ec={}; shared=[]; results={}; out=scoped(args.name)
    checkpoint=0
    def flush(): save(out,dict(ecpp=used_ec,shared=shared))
    for group in groups[args.shard::args.shards]:
        added=[]; base_roots=set()
        cases=[]
        for tag,h in group:
            if expired(): break
            rows=parent_rows(tag)+[(domain[tag]['pivot'],h)]
            st0=State(rows)
            wt=[p for p in wit if p not in st0.rows and st0.D%p==0]
            ex=ban_extras(rows,wt,CANDIDATES)
            if ex is None:
                print('ABUNDANCE ONLY',tag,h,flush=True); continue
            st=State(rows,(19,5,*ex))
            rs,_=F.split(st.D)
            rs={p for p in rs if ck(p)}
            base_roots.update(rs)
            cases.append((tag,h,st,rs,wt))
        for step in range(args.steps+1):
            if not cases or expired(): break
            next_cases=[]; wins=[]; linked=[]; touched=list(set(e+added))
            hints=sorted(touched,key=lambda item: (-int(item in added),item[0],item[1]))
            for tag,h,st,rs,wt in cases:
                if expired(): break
                roots,edges=transplant(st,rs,hints,maxdepth=args.depth or None)
                try: lb,w=score(st,roots,edges,args.head,record=True)
                except (RecursionError,ValueError) as exc:
                    print('skip',tag,h,type(exc).__name__,flush=True); continue
                results[tag,h]=floor10(lb)
                if lb>B:
                    # Remove invalid bank vertices conservatively before acceptance.
                    checked=[(p,q) for p,q in edges if ck(p) and ck(q)]
                    if len(checked)!=len(edges):
                        roots,edges=transplant(st,roots,checked)
                        lb=score(st,roots,edges,args.head)
                    if lb>B:
                        validate(st,roots,edges,args.head,ck)
                        wins.append((tag,h,roots,edges,wt,floor10(lb)))
                        continue
                next_cases.append((tag,h,st,rs,wt))
                if step==args.steps: continue
                seen=set(roots)|{p for p,_ in edges}|set(st.rows)|set(st.ban)
                for q,k,C in w:
                    if C<=1: continue
                    f,rem=G.split(C)
                    if rem<2**64 and prime64(rem): f[rem]=1
                    if rem>=2**64 and str(rem) in chains and ck(rem): f[rem]=1
                    for p in f:
                        if p not in seen and st.D%p:
                            linked.append((p,q)); seen.add(p)
            for tag,h,r,es,wt,lb in wins:
                s=dict(head=args.head,roots=r,edges=es,witness=wt,targets=[[tag,h,lb]])
                for st2 in shared[-len(group):]:
                    if st2['roots']==r and st2['edges']==es and st2['witness']==wt:
                        st2['targets'].append([tag,h,lb]); break
                else: shared.append(s)
                for p in r+[p for p,_ in es]+wt:
                    if p>=2**64: used_ec[str(p)]=chains[str(p)]
                print('WIN',tag,h,lb,'roots',len(r),'owners',len(es),'step',step,flush=True)
            if wins: flush()
            new=sorted(set(linked)-set(added))
            if not new: break
            added.extend(new)
            cases=next_cases
        checkpoint += 1
        if checkpoint%10==0:
            print('groups',checkpoint,'scored',len(results),'wins',sum(len(s['targets']) for s in shared),'current',group[0],max((results.get(k,0) for k in group),default=0),flush=True)
            scoped(args.name+'.ranks.json').write_text(json.dumps(sorted(((k[0],k[1],v) for k,v in results.items()),key=lambda x:-x[2])),encoding='utf-8')
        if expired(): break
    scoped(args.name+'.ranks.json').write_text(json.dumps(sorted(((k[0],k[1],v) for k,v in results.items()),key=lambda x:-x[2])),encoding='utf-8')
    flush()


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--discover',action='store_true')
    a.add_argument('--name',default='Forests.json.gz')
    a.add_argument('--seconds',type=int,default=300)
    a.add_argument('--head',type=int,default=64)
    a.add_argument('--limit',type=int,default=30000)
    a.add_argument('--steps',type=int,default=4)
    a.add_argument('--shard',type=int,default=0)
    a.add_argument('--shards',type=int,default=1)
    a.add_argument('--omit',nargs='*',default=())
    a.add_argument('--prior',default='')
    a.add_argument('--depth',type=int,default=0)
    a.add_argument('--prime-bank',nargs='*',default=())
    a.add_argument('--parent',nargs='*',default=())
    args=a.parse_args()
    must(0<=args.shard<args.shards<=8,'shards')
    d=data()
    if args.discover: discover(args,d)
    else: replay(scoped(args.name),d)


if __name__=='__main__':
    # -I excludes script directory; cert replay otherwise uses only stdlib.
    main()
