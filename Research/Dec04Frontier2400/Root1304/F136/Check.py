"""Cold exact split for the canonical (13,4):136 first fiber."""
import json,runpy,sys
from math import prod
from pathlib import Path
H=Path(__file__).resolve().parent
U=runpy.run_path(str(H.parent/'NextEven'/'Check.py'))
C,B,child_domain,exact_absence_bound,PrimeRegistry,load,req=(U[k] for k in
    ('C','B','child_domain','exact_absence_bound','PrimeRegistry','load','req'))
Q=130499706228654658170271427
BAD=(19,7,11,31)
ROWS=[(13,4),(30941,136)]


def verify(path):
    parent=U['P']; direct,_=parent['domain'](30941);_,hist=parent['history'](direct)
    req(136 in hist and not (H.parent/'Certificates'/'F136.v22').exists(),'not a distinct historical residual')
    packet,h=load(path)
    req(set(packet)=={'pivot','cases','ecpp'} and packet['pivot']==Q,'wrong packet scope')
    pr=PrimeRegistry(packet['ecpp']);used=set()
    def prime(q):
        if q>=2**64:used.add(q)
        return pr(q)
    def walk(rows,node,depth=0):
        req(type(node) is dict and depth<5,'invalid split node')
        s=C.State(rows)
        if set(node)=={'pivot','cases'}:
            q,cs=node['pivot'],node['cases']
            req(type(q) is int and q>2 and q not in s.rows and q not in s.bad and s.D%q==0 and prime(q),
                'pivot must be a certified forced prime')
            d,t=child_domain(rows,BAD,q); prepaid=C.valuation(s.D,q)
            req(s.X*s.D*q**max(0,t-1-prepaid)<=B<s.X*s.D*q**max(0,t-prepaid),'invalid monotone tail')
            req(type(cs) is dict and cs.keys()<=d.keys(),'out-of-domain exact child')
            out={e:walk(d[e],cs[e],depth+1) for e in sorted(cs,key=int)}
            remaining=[int(e) for e in d if e not in out or not out[e]['closed']]
            return {'pivot':q,'prepaid':prepaid,'bare_tail':t,'domain':list(map(int,d)),
                    'remaining':remaining,'children':out,'closed':not remaining}
        req(set(node)=={'roots','owners','head'},'invalid forest node')
        rt,ed,n=(node[k] for k in ('roots','owners','head'))
        C.validate_forest(s,rt,ed,n,prime)
        a=C.Forest(s,rt,ed,n).lower()[0];b=exact_absence_bound(rows,rt,ed,n,BAD,B)
        req(a==b and a>B,'forest not strictly over bound')
        return {'floor':len(str(a))-1,'roots':len(rt),'owners':len(ed),'closed':True}
    req(type(packet['cases']) is dict and packet['cases'].keys()<={'16','18','22'},'out-of-domain packaged child')
    t=walk(ROWS,{'pivot':Q,'cases':packet['cases']}); f=[1097,3320566819,92415556026500867,Q];s=C.sigma(30941,136)
    req(all(C.valuation(s,q)==1 and prime(q) for q in f),'invalid forced block factors')
    req(used==pr.subjects,'unused ECPP subjects')
    return {'key':[13,4],'first':136,'packet_sha256':h,'block_factors':f,'unchecked_quotient_digits':len(str(s//prod(f))),
            'result':t,'new_complete':[136] if t['closed'] else [],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Packet.json');req(r==load(H/'Receipt.json')[0],'cold replay differs from pinned receipt')
    print(json.dumps(r,indent=2))

if __name__=='__main__':main()
