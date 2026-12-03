"""Verify exact continuation of the e4:k18 split without counting its siblings twice."""
import json,runpy,sys
from pathlib import Path
from math import prod

H=Path(__file__).resolve().parent
P=H.parent
A=runpy.run_path(str(P/'Deep66E4'/'Check.py'))
V=A['V']; C=V['C']; B=V['B']; Q=V['Q']; req=V['require']; children=V['child_domain']


def verify(path):
    inherited=A['verify'](P/'Deep66E4'/'Split632591.json')
    req(inherited['remaining']==[2,4,12,16,18],'unexpected prior e4 residual')
    src,_=V['novel']['load'](P/'Novel'/'Split66.json')
    rows=[(7,24),(Q,66),(src['pivot'],2)]
    rows=children(rows,(19,),595311860829152636957)[0]['4']
    rows=children(rows,(19,),inherited['pivot'])[0]['18']
    d,digest=V['novel']['load'](path)
    req(type(d) is dict and set(d)=={'pivot','cases','ecpp'} and d['pivot']==2551,'unexpected split')
    pr=V['PrimeRegistry'](d['ecpp']); used=set()
    def prove(p):
        if p>=2**64:used.add(p)
        return pr(p)
    q=d['pivot']; s=C.State(rows)
    req(prove(q) and q not in s.rows and q not in s.bad and s.D%q==0,'split pivot is not forced prime')
    ds,tail=children(rows,(19,),q)
    cs=d['cases']; req(type(cs) is dict and cs and cs.keys()<=ds.keys(),'unexpected exact descendant')
    def walk(rr,node,depth=0):
        s=C.State(rr)
        if set(node)=={'abundance'}:
            ps=node['abundance']
            req(type(ps) is list and ps and all(type(p) is int and p>2 and p not in s.rows and p not in s.bad
                and s.D%p==0 and prove(p) for p in ps) and len(set(ps))==len(ps),'unforced or repeated abundance atom')
            minima=[(p,C.valuation(s.D,p)) for p in ps]; atoms=rr+minima
            a=prod(C.sigma(p,e) for p,e in atoms); b=prod(p**e for p,e in atoms)
            req(a>2*b,'abundance is not strict')
            return {'minima':dict((str(p),e) for p,e in minima),'excess_billionths_floor':(a-2*b)*10**9//b}
        if set(node)=={'pivot','cases'}:
            p,x=node['pivot'],node['cases']
            req(depth<3 and type(p) is int and p>2 and p not in s.rows and p not in s.bad
                and prove(p) and s.D%p==0,'invalid nested split pivot')
            ys,t=children(rr,(19,),p)
            req(type(x) is dict and x.keys()==ys.keys(),'nested exact descendant omitted')
            return {'pivot':p,'tail':t,'leaves':{k:walk(ys[k],x[k],depth+1) for k in sorted(ys,key=int)}}
        req(set(node)=={'roots','owners','head'},'incorrect forest fields')
        rt,es,h=(node[k] for k in ('roots','owners','head'))
        req(type(rt) is list and all(type(p) is int and p>2 for p in rt) and type(es) is list
            and all(type(e) is list and len(e)==2 and all(type(p) is int and p>2 for p in e) for e in es),
            'invalid forest atoms')
        C.validate_forest(s,rt,es,h,prove)
        a=C.Forest(s,rt,es,h).lower()[0]; b=V['exact_absence_bound'](rr,rt,es,h,(19,),B)
        req(a==b and a>B,'forest did not give identical strict lower bounds')
        return {'floor':len(str(a))-1,'roots':len(rt),'owners':len(es)}
    leaves={e:walk(ds[e],cs[e]) for e in sorted(cs,key=int)}
    req(used==pr.subjects,'extraneous ECPP proof')
    opened=sorted(map(int,ds.keys()-cs.keys()))
    return {'scope':[66,2,4,18],'inherited_e4_sha256':inherited['packet_sha256'],'packet_sha256':digest,
            'pivot':q,'domain':list(map(int,ds)),'tail':tail,'open':opened,'leaves':leaves,
            'complete_k18':not opened,'remaining_under_e4':[2,4,12,16] if not opened else inherited['remaining'],
            'new_complete':[],'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Split2551.json')
    req(r==json.loads((H/'Receipt.json').read_bytes()),'replay differs from pinned receipt')
    print(json.dumps(r,indent=2))


if __name__=='__main__':main()
