"""Stdlib-only replay for complete root7 (7,24) first fibers, no search dependencies."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]/'Dec04Frontier2400/Root724'
sys.path.insert(0,str(ROOT))
from Replay import B, C, Q, PrimeRegistry, domain, exact_absence_bound, require
from Recheck import child_domain

OPEN=(2,4,6,8,10,12,14,18,20,22,24,26,30,32,34,36,40,42,46,52,58,60)


def unique(items):
    obj={}
    for k,v in items:
        require(k not in obj,f'duplicate key {k}')
        obj[k]=v
    return obj


def verify(path):
    require(__debug__,'do not run with -O')
    raw=path.read_bytes()
    packet=json.loads(raw,object_pairs_hook=unique)
    require(type(packet) is dict and set(packet)=={'key','first','proof','ecpp'} and packet['key']==[7,24], 'bad packet header')
    f=packet['first']
    require(type(f) is int and f in OPEN and f in domain()[0], 'not an open, directly compatible first value')
    pr=PrimeRegistry(packet['ecpp'])
    used=set()

    def prime(p):
        if p>=2**64:
            used.add(p)
        return pr(p)

    def walk(rows,node,depth):
        require(type(node) is dict and depth<=5,'invalid node')
        state=C.State(rows)
        require(not state.conflict and state.bad==(19,),'invalid exact scope')
        if set(node)=={'pivot','cases'}:
            q,cases=node['pivot'],node['cases']
            require(type(q) is int and q>2 and q not in state.rows and q not in state.bad and state.D%q==0 and prime(q),'unforced split pivot')
            ds,tail=child_domain(rows,(19,),q)
            require(type(cases) is dict and cases.keys()==ds.keys(),'split differs from complete compatible domain')
            return {'pivot':q,'domain':list(map(int,ds)),'tail':tail,
                    'cases':{k:walk(rr,cases[k],depth+1) for k,rr in ds.items()}}
        require(set(node)=={'roots','owners','head'},'invalid forest fields')
        roots, owners, head=(node[k] for k in ('roots','owners','head'))
        require(type(roots) is list and all(type(q) is int and q>2 for q in roots)
                and type(owners) is list and all(type(e) is list and len(e)==2
                and all(type(q) is int and q>2 for q in e) for e in owners), 'invalid forest labels')
        C.validate_forest(state,roots,owners,head,prime)
        a=C.Forest(state,roots,owners,head).lower()[0]
        b=exact_absence_bound(rows,roots,owners,head,(19,),B)
        require(a==b and a>B,'forest failed equal strict integer bounds')
        return {'floor':len(str(a))-1,'roots':len(roots),'owners':len(owners)}

    proof=walk([(7,24),(Q,f)],packet['proof'],0)
    require(used==pr.subjects,'extraneous ECPP subject')
    return {'key':[7,24],'first':f,'sha256':sha256(raw).hexdigest(),'proof':proof,
            'new_complete':[f],'key_closed':False,'shards_claimed':0}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('packet',type=Path)
    args=p.parse_args()
    start=perf_counter()
    print(json.dumps(verify(args.packet),indent=2))
    print(f'cold replay {perf_counter()-start:.4f} s',file=sys.stderr)


if __name__=='__main__':
    main()
