"""Cold replay exact e6 continuations, without closing their parent unless exhaustive."""
import json,runpy,sys
from math import prod
from pathlib import Path

H=Path(__file__).resolve().parent
D=runpy.run_path(str(H.parent/'Deep66Further'/'Check.py'))
V=D['V']; C=V['C']; B=V['B']; Q=V['Q']; req=V['require']; children=V['child_domain']


def verify(path):
    previous=D['verify'](H.parent/'Deep66Further'/'Split2551.json')
    req(previous['remaining_third_exponents']==[2,4,6] and previous['fourth_12_closed'],'unexpected inherited residual')
    p=H.parent/'Novel'/'Split66.json'; source,_=V['novel']['load'](p)
    rows=[(7,24),(Q,66),(source['pivot'],2)]
    rows=children(rows,(19,),595311860829152636957)[0]['6']
    d,digest=V['novel']['load'](path)
    req(type(d) is dict and set(d)=={'pivot','cases','ecpp'} and d['pivot']==2551,'invalid scope')
    prime=V['PrimeRegistry'](d['ecpp']); used=set()
    def prove(p):
        if p>=2**64:used.add(p)
        return prime(p)
    q=d['pivot'];st=C.State(rows)
    req(q not in st.rows and q not in st.bad and prove(q) and st.D%q==0,'split prime is not forced')
    ds,tail=children(rows,(19,),q); cs=d['cases']
    req(type(cs) is dict and cs and cs.keys()<=ds.keys(),'unexpected exact exponent')
    leaves={}
    for e in sorted(cs,key=int):
        node=cs[e]; rr=ds[e]; s=C.State(rr)
        if set(node)=={'abundance'}:
            ps=node['abundance']
            req(type(ps) is list and ps and all(type(p) is int and p>2 and prove(p) and p not in s.rows
                    and p not in s.bad and s.D%p==0 for p in ps) and len(set(ps))==len(ps),
                    'abundance atoms not distinct forced primes')
            minima=[(p,C.valuation(s.D,p)) for p in ps]
            atoms=rr+minima
            a=prod(C.sigma(p,h) for p,h in atoms); b=prod(p**h for p,h in atoms)
            req(a>2*b,'minimum-exponent abundancy is not strict')
            leaves[e]={'minima':dict((str(p),h) for p,h in minima),'excess_floor_billionths':(a-2*b)*10**9//b}
        else:
            req(set(node)=={'roots','owners','head'},'invalid forest fields')
            r,o,h=(node[k] for k in ('roots','owners','head'))
            req(type(r) is list and all(type(p) is int and p>2 for p in r) and type(o) is list
                and all(type(pair) is list and len(pair)==2 and all(type(p) is int and p>2 for p in pair) for pair in o),
                'invalid forest labels')
            C.validate_forest(s,r,o,h,prove)
            a=C.Forest(s,r,o,h).lower()[0]; b=V['exact_absence_bound'](rr,r,o,h,(19,),B)
            req(a==b and a>B,'not a strict forest exclusion')
            leaves[e]={'floor':len(str(a))-1,'roots':len(r),'owners':len(o)}
    req(used==prime.subjects,'unused prime proof')
    rem=sorted(map(int,ds.keys()-cs.keys()))
    return {'scope':[66,2,6],'prior_continuation_sha256':previous['packet_sha256'], 'packet_sha256':digest,
            'pivot':q,'domain':list(map(int,ds)),'tail':tail,'remaining':rem,'leaves':leaves,
            'complete_e6':not rem,'new_complete':[],'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Split2551.json')
    req(r==json.loads((H/'Receipt.json').read_bytes()),'replay differs from pinned receipt')
    print(json.dumps(r,indent=2))


if __name__=='__main__':main()
