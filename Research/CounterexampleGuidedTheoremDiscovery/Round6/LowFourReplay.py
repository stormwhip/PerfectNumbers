"""Cold complete-first (7,24):f=4 replay, validating the branch-specific 3 ban."""
import argparse
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round4'))
from LowSeven import PIVOTS, over_two, sig
from Batch7ScalingReplay import B,C,Q,PrimeRegistry,child_domain,domain,exact_absence_bound,require,unique

P=PIVOTS[4]
ROWS=[(7,24),(Q,4)]
BAD=(19,3)


def verify(path):
    require(__debug__,'do not use -O')
    sys.set_int_max_str_digits(0)
    raw=Path(path).read_bytes(); packet=json.loads(raw,object_pairs_hook=unique)
    require(set(packet)=={'key','first','pivot','cases','ecpp'} and packet['key']==[7,24]
            and type(packet['first']) is int and packet['first']==4 and 4 in domain()[0]
            and type(packet['pivot']) is int and packet['pivot']==P, 'bad scope')
    ecpp=packet['ecpp']; used=set()
    require(type(ecpp) is dict,'bad ECPP table')

    @cache
    def prime(q):
        if q<2**64: return C.pc.prime64(q)
        key=str(q); used.add(key)
        return key in ecpp and PrimeRegistry({key:ecpp[key]})(q)

    require(all(prime(q) for q in (3,5,7,19,Q,P)) and sig(Q,4)==5*P,'bad compulsory output')
    require(3%4==3 and over_two([(7,24),(3,2),(5,1)]),'failed abundance ban')
    old, tail=child_domain(ROWS,(19,),P); live, narrow_tail=child_domain(ROWS,BAD,P)
    odd=sorted(old.keys()-live.keys(),key=int)
    require(tail==narrow_tail==44 and odd==['1','5','9','13','21'] and live.keys()<=old.keys(), 'domain mismatch')
    require(all(P%3==2 and int(g)%2 and sig(P,int(g))%3==0 for g in odd),'bad excluded branch')
    cases=packet['cases']
    require(type(cases) is dict and cases.keys()==live.keys(), 'not full live domain')
    proof={}
    for g,rows in live.items():
        leaf=cases[g]; require(type(leaf) is dict and set(leaf)=={'roots','owners','head'},'bad leaf fields')
        rt,own,head=(leaf[k] for k in ('roots','owners','head'))
        require(type(rt) is list and all(type(q) is int and q>2 for q in rt) and
                type(own) is list and all(type(e) is list and len(e)==2 and all(type(q) is int and q>2 for q in e) for e in own)
                and type(head) is int and 1<=head<=1024,'bad leaf labels')
        s=C.State(rows,absent=(3,)); require(s.bad==BAD and not s.conflict,'bad prefix')
        C.validate_forest(s,rt,own,head,prime)
        a=C.Forest(s,rt,own,head).lower()[0]; b=exact_absence_bound(rows,rt,own,head,BAD,B)
        require(a==b and a>B,'strict equal integer replay failed')
        proof[g]={'floor':len(str(a))-1,'roots':len(rt),'owners':len(own)}
    require(used==set(ecpp),'unused ECPP subjects')
    return {'key':[7,24],'first':4,'pivot':P,'old':list(map(int,old)),'bare_tail':tail,
            'proved_absent':list(BAD),'absence_closed':list(map(int,odd)), 'forest_cases':proof,
            'closed':list(map(int,old)),'open':[],'open_paths':[], 'new_complete':[4], 'key_closed':False,
            'shards_claimed':0,'ecpp_subjects':len(used),'sha256':sha256(raw).hexdigest()}


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('packet',type=Path); args=ap.parse_args()
    print(json.dumps(verify(args.packet),indent=2))
