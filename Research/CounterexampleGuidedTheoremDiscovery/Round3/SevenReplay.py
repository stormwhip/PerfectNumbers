"""Stdlib-only replay for Round3 root7 conditional coverage, including partial splits."""
import argparse
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round2'))
from Batch7ScalingReplay import (B,C,Q,PrimeRegistry,child_domain,domain,
                                exact_absence_bound,require,unique)

OPEN=(2,4,6,8,10,12,14,18,22,24,26,30,36,40,42,46,52,58,60)


def verify(path):
    require(__debug__,'do not run with -O')
    raw=path.read_bytes()
    packet=json.loads(raw,object_pairs_hook=unique)
    require(type(packet) is dict and set(packet)=={'key','first','proof','ecpp'} and packet['key']==[7,24], 'bad packet header')
    f=packet['first']
    require(type(f) is int and f in OPEN and f in domain()[0],'not a Round3 open first fibre')
    # The shared V22 registry loader limits each registry to 128 subjects. A
    # tree can need more; check each used chain with that same singleton kernel.
    ecpp=packet['ecpp']
    require(type(ecpp) is dict,'invalid ECPP table')
    used=set(); proved=[]; gaps=[]

    @cache
    def prime(p):
        if p<2**64:
            return C.pc.prime64(p)
        q=str(p)
        used.add(q)
        return q in ecpp and PrimeRegistry({q:ecpp[q]})(p)

    def walk(rows,node,depth):
        require(type(node) is dict and depth<=5,'invalid node')
        state=C.State(rows)
        require(not state.conflict and state.bad==(19,),'invalid exact scope')
        if set(node)=={'pivot','cases'}:
            q,cases=node['pivot'],node['cases']
            require(type(q) is int and q>2 and q not in state.rows and q not in state.bad and state.D%q==0 and prime(q),'unforced split pivot')
            ds,tail=child_domain(rows,(19,),q)
            require(type(cases) is dict and cases.keys()<=ds.keys(),'split outside complete compatible domain')
            for g,rr in ds.items():
                if g not in cases:
                    gaps.append(rr[2:])
            return {'pivot':q,'domain':list(map(int,ds)),'tail':tail,'missing':[int(g) for g in ds if g not in cases],
                    'cases':{g:walk(rr,cases[g],depth+1) for g,rr in ds.items() if g in cases}}
        require(set(node)=={'roots','owners','head'},'invalid forest fields')
        roots,owners,head=(node[k] for k in ('roots','owners','head'))
        require(type(roots) is list and all(type(q) is int and q>2 for q in roots)
                and type(owners) is list and all(type(e) is list and len(e)==2
                and all(type(q) is int and q>2 for q in e) for e in owners),'invalid forest labels')
        C.validate_forest(state,roots,owners,head,prime)
        a=C.Forest(state,roots,owners,head).lower()[0]
        b=exact_absence_bound(rows,roots,owners,head,(19,),B)
        require(a==b and a>B,'forest failed equal strict integer bounds')
        proved.append(rows[2:])
        return {'floor':len(str(a))-1,'roots':len(roots),'owners':len(owners)}

    tree=walk([(7,24),(Q,f)],packet['proof'],0)
    require(used==set(ecpp),'unused ECPP subjects')
    return {'key':[7,24],'first':f,'sha256':sha256(raw).hexdigest(),'ecpp_subjects':len(used),
            'proof':tree,'strict_leaf_paths':proved,'open_paths':gaps,
            'new_complete':[f] if not gaps else [],'key_closed':False,'shards_claimed':0}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('packet',type=Path,nargs='+')
    for path in p.parse_args().packet:
        start=perf_counter()
        print(json.dumps(verify(path),indent=2))
        print(f'{path.name}: cold replay {perf_counter()-start:.4f} s',file=sys.stderr)


if __name__=='__main__':
    main()
