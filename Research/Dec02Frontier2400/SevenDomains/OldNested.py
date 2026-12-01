"""Nested exact proof for frozen explicit old cells; no contribution to the 22-null ledger."""
from pathlib import Path
import sys,argparse
from datetime import datetime,timedelta,timezone
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent))
from OldExact import frozen,rows
from DomainCore import State,Fact,B,floor10,must,prime64,sieve
from VerifyBatch import CANDIDATES,load,save,scoped,donor_sets
from ForestCore import score,validate,transplant,make_checker,ban_extras
from ShortSplit import split,sources


def replay(path):
    f=frozen(); pack=load(path); allc=pack['ecpp']; ck=make_checker(allc); used=set(); done=set(); considered=set()
    must(0<pack['sieve']<=100000,'sieve'); small=set(sieve(pack['sieve']))
    def p(q):
        if q>=2**64: used.add(str(q))
        return ck(q)
    for z in pack['records']:
        t,h,r=z['tag'],z['h'],z['pivot']; key=t,h; a=f[t]; must(h in a['exponents'] and key not in considered,'frozen/duplicate');considered.add(key)
        rr=rows(t,a['pivot'],h,p); f0=z['primes']; must(all(prime64(q) for q in f0),'primes')
        must(p(r),'split prime'); w=z['witness'];must(all(p(q) for q in w),'witness prime')
        bans=ban_extras(rr,w,CANDIDATES); must(bans is not None,'abundancy already contradicts')
        st=State(rr,(19,5,*bans)); tail,lost,keep=split(st,r,Fact(small|set(f0))); must(tail==z['tail'],'nested tail')
        seen=set()
        for k,v in z['kids'].items():
            k=int(k);must(k not in seen and k in keep,'spurious child');seen.add(k);st2=keep[k]
            if 'support' in v:
                from SupportSplit import replay_record
                su=v['support'];must(su['tag']==t and su['h']==h and su['child']==[r,k],'nested support scope')
                must(replay_record(su,list(st2.rows.items())),'incomplete nested support receipt')
                continue
            wt=v['witness'];must(all(p(q) for q in wt),'child witness prime'); ex=ban_extras(list(st2.rows.items()),wt,CANDIDATES)
            if v.get('abundance'):
                must(ex is None,'false abundance');continue
            must(ex is not None,'missed abundance'); xx=State(list(st2.rows.items()),tuple(dict.fromkeys((*st2.ban,*ex))))
            R,E,head=v['roots'],v['edges'],v['head']; validate(xx,R,E,head,p); lb=score(xx,R,E,head)
            must(lb>B and floor10(lb)==v['floor'],'non-strict')
        left=set(keep)-seen;print('PASS OLD NESTED',t,h,'root',r,'tail',tail,'arithmetic',len(lost),'covered',sorted(seen),'remaining',sorted(left),flush=True)
        if not left:done.add(key)
    must(used==set(allc),'unused witnesses',used^set(allc));print('PASS OLD NESTED COMPLETE',sorted(done),flush=True)
    return done
