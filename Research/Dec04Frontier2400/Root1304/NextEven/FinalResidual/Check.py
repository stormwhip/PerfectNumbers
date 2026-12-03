"""Replay at most three open f166 cells after freezing the prior two packets."""
import json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent
K4=runpy.run_path(str(H.parent/'ResidualA6Z1K4'/'Check.py'))
U=K4['U']
C,B,child_domain,exact_absence_bound,PrimeRegistry,load,req=(U[k] for k in
    ('C','B','child_domain','exact_absence_bound','PrimeRegistry','load','req'))
PATHS={'K6':(6,1,6),'L1':(6,2,1),'L2':(6,2,2)}


def verify(path):
    k=H.parent/'ResidualA6Z1K4';r4=K4['verify'](k/'Forest.json');old,h4=load(k/'Receipt.json')
    req(r4==old and r4['remaining_under_A6_Z1']==[6] and r4['remaining_under_A6_Z2']==[1,2],
        'unexpected inherited residual')
    prior,_=load(H.parent/'Receipt.json');packet,h=load(path)
    req(set(packet)=={'cases','ecpp'} and type(packet['cases']) is dict
        and packet['cases'].keys()<=PATHS.keys(),'unexpected residual cases')
    pr=PrimeRegistry(packet['ecpp']);used=set()
    def prove(q):
        if q>=2**64:used.add(q)
        return pr(q)
    def verify_node(rows,node,depth=0):
        req(type(node) is dict and depth<4,'malformed proof node')
        s=C.State(rows)
        if set(node)=={'pivot','cases'}:
            q,cs=node['pivot'],node['cases']
            req(type(q) is int and q>2 and q not in s.rows and q not in s.bad and s.D%q==0 and prove(q),
                'nonforced pivot')
            ds,t=child_domain(rows,U['BAD'],q)
            req(type(cs) is dict and cs.keys()<=ds.keys(),'out-of-domain child')
            nested={e:verify_node(ds[e],cs[e],depth+1) for e in sorted(cs,key=int)}
            remain=sorted(int(e) for e in ds if e not in nested or not nested[e]['closed'])
            return {'pivot':q,'bare_tail':t,'domain':list(map(int,ds)),'remaining':remain,'children':nested,'closed':not remain}
        req(set(node)=={'roots','owners','head'},'malformed forest')
        rt,ed,c=(node[k] for k in ('roots','owners','head'))
        C.validate_forest(s,rt,ed,c,prove)
        a=C.Forest(s,rt,ed,c).lower()[0]; b=exact_absence_bound(rows,rt,ed,c,U['BAD'],B)
        req(a==b and a>B,'forest not strictly over bound')
        return {'floor':len(str(a))-1,'roots':len(rt),'owners':len(ed),'closed':True}
    leaves={}
    for key in sorted(packet['cases']):
        rows=U['ROWS']; node=prior['result']
        for e in PATHS[key]:
            q=node['pivot']; ds,t=child_domain(rows,U['BAD'],q)
            req(e in node['open'] and list(map(int,ds))==node['domain'] and t==node['tail'],'incorrect inherited exact cell')
            rows=ds[str(e)];node=node['children'].get(str(e))
        req(node is None,'expected prior open leaf')
        leaves[key]=verify_node(rows,packet['cases'][key])
    req(used==pr.subjects,'unused ECPP proofs')
    remaining=[k for k in PATHS if k not in leaves or not leaves[k]['closed']]
    return {'key':[13,4],'first':166,'k4_sha256':h4,'packet_sha256':h,'leaves':leaves,'remaining':remaining,
            'new_complete':[166] if not remaining else [],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    r=verify(H/'Packet.json');req(r==load(H/'Receipt.json')[0],'cold replay differs from pinned receipt')
    print(json.dumps(r,indent=2))

if __name__=='__main__':main()
