"""Exact f162 last-child check, composing the unchanged first packet."""
import json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent
P=runpy.run_path(str(H.parent/'Check.py'))
C,B,child_domain,exact_absence_bound,PrimeRegistry,load,req=(P[k] for k in
    ('C','B','child_domain','exact_absence_bound','PrimeRegistry','load','req'))
Q=P['Q']; R=5646949116185553661; OLD=3917


def verify(path):
    prior,h0=load(H.parent/'Receipt.json'); req(prior==P['verify'](H.parent/'Packet.json'),'prior receipt drift')
    req(prior['result']['remaining']==[10] and not prior['new_complete'],'unexpected inherited residual')
    ds,_=child_domain(P['ROWS'],P['BAD'],Q); rows=ds['10']; st=C.State(rows); s=C.sigma(Q,10)
    req(all(C.pc.prime64(q) and C.valuation(s,q)==1 and C.valuation(st.D,q)==1 for q in (OLD,R)),
        'uncertified exact factor')
    quotient=s//(OLD*R)
    packet,h=load(path); req(set(packet)=={'case','ecpp'},'unexpected packet')
    registry=PrimeRegistry(packet['ecpp']); used=set()
    def prime(q):
        if q>=2**64:used.add(q)
        return registry(q)
    def walk(rs,n,depth=0):
        req(type(n) is dict and depth<5,'invalid proof node'); a=C.State(rs)
        if set(n)=={'pivot','cases'}:
            p,cs=n['pivot'],n['cases']
            req(type(p) is int and p>2 and p not in a.rows and p not in a.bad and a.D%p==0 and prime(p),
                'pivot not certified forced')
            req(depth or p==R,'wrong top split pivot')
            sub,t=child_domain(rs,P['BAD'],p); v=C.valuation(a.D,p)
            req(a.X*a.D*p**max(0,t-1-v)<=B<a.X*a.D*p**max(0,t-v),'bad monotone tail')
            req(type(cs) is dict and cs.keys()<=sub.keys(),'out-of-domain exact child')
            out={e:walk(sub[e],cs[e],depth+1) for e in sorted(cs,key=int)}
            rem=[int(e) for e in sub if e not in out or not out[e]['closed']]
            return {'pivot':p,'prepaid':v,'domain':list(map(int,sub)),'bare_tail':t,'remaining':rem,'children':out,'closed':not rem}
        req(set(n)=={'roots','owners','head'},'malformed forest')
        rt,ed,head=(n[k] for k in ('roots','owners','head'))
        C.validate_forest(a,rt,ed,head,prime)
        x=C.Forest(a,rt,ed,head).lower()[0]; y=exact_absence_bound(rs,rt,ed,head,P['BAD'],B)
        req(x==y and x>B,'forest does not strictly exceed cap')
        return {'floor':len(str(x))-1,'roots':len(rt),'owners':len(ed),'closed':True}
    result=walk(rows,packet['case']);req(used==registry.subjects,'unused ECPP subject')
    return {'key':[13,4],'first':162,'last_parent_exponent':10,'inherited_sha256':h0,'packet_sha256':h,
            'certified_output_factors':{str(OLD):1,str(R):1},'untreated_quotient_digits':len(str(quotient)),
            'result':result,'new_complete':[162] if result['closed'] else [],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Packet.json');req(r==load(H/'Receipt.json')[0],'pinned receipt differs');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
