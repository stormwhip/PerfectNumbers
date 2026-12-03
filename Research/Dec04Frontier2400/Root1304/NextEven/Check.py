"""Exact independent replay of the targeted f166 block split."""
import json,runpy,sys
from hashlib import sha256
from math import prod
from pathlib import Path
H=Path(__file__).resolve().parent
P=runpy.run_path(str(H.parent/'Replay.py'))
sys.path.insert(0,str(H.parents[2]/'AstraFinalAfternoon2400/Overnight7ThirtyFour'))
from Recheck import C,B,child_domain,exact_absence_bound
from BigPrime import PrimeRegistry
A=17524520117257100848430454128587
Z=1401893420449242755720400276112069
ROWS=[(13,4),(30941,166)]
BAD=(19,7,11,31)


def req(ok,message):
    if not ok:raise ValueError(message)


def load(path):
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    def unique(items):
        d={}
        for k,v in items:
            req(k not in d,'duplicate JSON field')
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique),sha256(raw).hexdigest()


def verify(path):
    direct,_=P['domain'](30941);_,historical=P['history'](direct)
    req(166 in historical and not (H.parent/'Certificates'/'F166.v22').exists(),'not a distinct historical residual')
    obj,digest=load(path)
    req(set(obj)=={'pivot','cases','ecpp'} and obj['pivot']==A,'unexpected packet scope')
    pr=PrimeRegistry(obj['ecpp']);used=set()
    def prove(q):
        if q>=2**64:used.add(q)
        return pr(q)
    def walk(rows,node,depth=0):
        req(isinstance(node,dict) and depth<6,'malformed tree')
        st=C.State(rows)
        if set(node)=={'pivot','cases'}:
            q,cs=node['pivot'],node['cases']; req(type(q) is int and q>2 and q not in st.rows and q not in st.bad
                    and st.D%q==0 and prove(q),'split pivot not certified forced')
            ds,tail=child_domain(rows,BAD,q);req(isinstance(cs,dict) and cs.keys()<=ds.keys(),'out-of-domain child')
            leaves={e:walk(ds[e],cs[e],depth+1) for e in sorted(cs,key=int)}
            open_=sorted(int(k) for k in ds if k not in leaves or not leaves[k]['complete'])
            return {'pivot':q,'prepaid':C.valuation(st.D,q),'domain':list(map(int,ds)),'tail':tail,
                    'open':open_,'children':leaves,'complete':not open_}
        if set(node)=={'abundance'}:
            ps=node['abundance'];req(type(ps) is list and ps and all(type(q) is int and q>2 and q not in st.rows
                and q not in st.bad and st.D%q==0 and prove(q) for q in ps) and len(set(ps))==len(ps),'invalid abundance premises')
            v=[(q,C.valuation(st.D,q)) for q in ps]; n=prod(C.sigma(q,e) for q,e in rows+v);d=prod(q**e for q,e in rows+v)
            req(n>2*d,'non-strict abundance witness');return {'abundance_minima':dict((str(q),e) for q,e in v),'complete':True}
        req(set(node)=={'roots','owners','head'},'invalid forest terms')
        r,ed,h=(node[k] for k in ('roots','owners','head'))
        req(type(r) is list and all(type(p) is int and p>2 for p in r) and type(ed) is list and not ed,'expected zero-owner forest')
        C.validate_forest(st,r,ed,h,prove)
        a=C.Forest(st,r,ed,h).lower()[0];b=exact_absence_bound(rows,r,ed,h,BAD,B)
        req(a==b and a>B,'non-strict or inconsistent forest witness')
        return {'floor':len(str(a))-1,'roots':len(r),'complete':True}
    result=walk(ROWS,{'pivot':obj['pivot'],'cases':obj['cases']})
    fs=[2065517791,A,Z];base=C.sigma(30941,166);m=prod(fs)
    req(base%m==0 and all(C.valuation(base,p)==1 and prove(p) for p in fs),
        'factor multiplicity or primality differs')
    req(used==pr.subjects,'unused ECPP proof')
    return {'key':[13,4],'first':166,'packet_sha256':digest,'block_factors':fs,'unchecked_residual_digits':len(str(base//m)),
            'result':result,'new_complete':[166] if result['complete'] else [],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Split166.json'); req(r==load(H/'Receipt.json')[0],'replay differs from pinned receipt')
    print(json.dumps(r,indent=2))

if __name__=='__main__':main()
