"""Standard (7,24) proof trees with independently certified local absence masks."""
import argparse
from functools import cache
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round2'))
from Batch7ScalingReplay import B,C,Q,PrimeRegistry,child_domain,domain,exact_absence_bound,require,unique

KEY=(7,24)
BASE=(19,)


def sigma(p,h):
    return (p**(h+1)-1)//(p-1)


def positive_witness(rows,p):
    """Find a fixed input or certified exact row output making p divide N."""
    for q,h in rows:
        if q==p:
            return {'kind':'input','row':[q,h]}
    for q,h in rows:
        divisible = (h+1)%p==0 if q%p==1 else pow(q,h+1,p)==1
        if divisible:
            return {'kind':'sigma','row':[q,h]}
    return None


def derive_absences(rows):
    """Get {absent_prime: evidence} under an authenticated exact prefix.

    The caller must authenticate the fixed rows as distinct true prime powers.
    No forest root, packet claim, presumed primality, or future branch is used.
    With both inputs forced this returns both consequences of an impossible
    prefix; applying either mask to that prefix as an open branch is rejected.
    """
    require(bool(rows) and tuple(rows[0])==KEY,'expected (7,24) root')
    require(len({p for p,h in rows})==len(rows) and all(type(p) is int and p>=3 and p%2
            and type(h) is int and h>0 for p,h in rows),'malformed exact rows')
    # Euler puts every prime ≡3 (mod 4) outside the Euler slot. Therefore
    # positive 3 has exponent at least 2, while positive 5 has at least 1.
    abundant=(KEY,(3,2),(5,1))
    require(3%4==3 and prod(sigma(p,h) for p,h in abundant)>2*prod(p**h for p,h in abundant),
            'abundance rule failed')
    out={}
    for absent,positive in ((3,5),(5,3)):
        witness=positive_witness(rows,positive)
        if witness:
            out[absent]={'positive':positive,**witness}
    return out


def declarations(xs):
    require(type(xs) is list and all(type(p) is int and p>2 for p in xs)
            and xs==sorted(set(xs)) and not (set(xs)&set(BASE)), 'malformed extra absences')
    return tuple(xs)


def verify(path):
    """Verify standard packet plus optional exact-node forest/split masks."""
    raw=Path(path).read_bytes()
    result=verify_packet(json.loads(raw,object_pairs_hook=unique))
    return {**result,'sha256':sha256(raw).hexdigest()}


def verify_packet(packet):
    require(__debug__,'do not run with -O')
    sys.set_int_max_str_digits(0)
    require(type(packet) is dict and set(packet)=={'key','first','proof','ecpp'} and packet['key']==list(KEY),
            'bad packet header')
    f=packet['first']; require(type(f) is int and f in domain()[0],'not a compatible exact first')
    ecpp=packet['ecpp']; require(type(ecpp) is dict,'bad ECPP table')
    used=set(); proved=[]; gaps=[]; absence_paths=[]

    @cache
    def prime(p):
        if p<2**64: return C.pc.prime64(p)
        q=str(p)
        used.add(q)
        return q in ecpp and PrimeRegistry({q:ecpp[q]})(p)

    def walk(rows,node,inherited,depth):
        require(type(node) is dict and depth<=5,'invalid node')
        fields=set(node)
        split=fields in ({'pivot','cases'},{'pivot','cases','absent'})
        wrapped=fields=={'forest','absent'}
        require(split or wrapped or fields=={'roots','owners','head'},'bad node schema')
        local=declarations(node['absent']) if 'absent' in node else ()
        extra=tuple(sorted(set(inherited)|set(local)))
        inferred=derive_absences(rows) if extra else {}
        require(set(extra)<=inferred.keys(),'unsupported absence at this exact node')
        bad=BASE+extra
        state=C.State(rows,absent=extra)
        require(not state.conflict and state.bad==bad,'invalid exact scope or contradictory absence')
        evidence={str(p):inferred[p] for p in extra}
        if split:
            q,cases=node['pivot'],node['cases']
            require(type(q) is int and q>2 and q not in state.rows and q not in bad and state.D%q==0 and prime(q),
                    'unforced split pivot')
            ds,tail=child_domain(rows,bad,q)
            previous,old_tail=child_domain(rows,BASE,q) if extra else (ds,tail)
            require(ds.keys()<=previous.keys() and tail==old_tail,'invalid narrowed child domain')
            require(type(cases) is dict and cases.keys()<=ds.keys(),'case outside live exact domain')
            eliminated=[int(g) for g,rr in previous.items() if g not in ds]
            missing=[int(g) for g,rr in ds.items() if g not in cases]
            gaps.extend(ds[str(g)][2:] for g in missing)
            absence_paths.extend(previous[str(g)][2:] for g in eliminated)
            normalized={}
            for g,rr in previous.items():
                if g not in ds:
                    normalized[g]={'strict_arithmetic':True}
                elif g in cases:
                    normalized[g]=walk(ds[g],cases[g],extra,depth+1)
            return {'pivot':q,'domain':list(map(int,previous)),'live_domain':list(map(int,ds)),'tail':old_tail,
                    'absence_closed':eliminated,'active_absent':list(bad),'evidence':evidence,'missing':missing,
                    'cases':normalized}
        forest=node['forest'] if wrapped else node
        require(type(forest) is dict and set(forest)=={'roots','owners','head'},'bad forest fields')
        roots,owners,head=(forest[k] for k in ('roots','owners','head'))
        require(type(roots) is list and all(type(q) is int and q>2 for q in roots)
                and type(owners) is list and all(type(e) is list and len(e)==2
                and all(type(q) is int and q>2 for q in e) for e in owners)
                and type(head) is int and 1<=head<=1024,'bad forest labels or head')
        C.validate_forest(state,roots,owners,head,prime)
        a=C.Forest(state,roots,owners,head).lower()[0]
        b=exact_absence_bound(rows,roots,owners,head,bad,B)
        require(a==b and a>B,'forest failed equal strict integer bounds')
        proved.append(rows[2:])
        return {'floor':len(str(a))-1,'roots':len(roots),'owners':len(owners),'active_absent':list(bad),
                'evidence':evidence}

    tree=walk([KEY,(Q,f)],packet['proof'],(),0)
    require(used==set(ecpp),'unused ECPP subjects')
    return {'key':list(KEY),'first':f,'ecpp_subjects':len(used),'proof':tree,'strict_leaf_paths':proved,
            'absence_paths':absence_paths,'open_paths':gaps,'new_complete':[f] if not gaps else [],
            'key_closed':False,'shards_claimed':0}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('packet',type=Path,nargs='+')
    args=parser.parse_args()
    for path in args.packet:
        print(json.dumps(verify(path),indent=2))
