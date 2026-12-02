"""Exact nested low-child replay for the frozen (13,4):150 partial split."""
import contextlib,io,json,runpy,sys
from pathlib import Path
H=Path(__file__).resolve().parent
F=runpy.run_path(str(H.parent/'Replay.py'))
U=runpy.run_path(str(H.parents[1]/'NextEven'/'Check.py'))
C,B,child_domain,exact_absence_bound,PrimeRegistry,load,req=(U[k] for k in
    ('C','B','child_domain','exact_absence_bound','PrimeRegistry','load','req'))
BAD=(19,7,11,31)
Q=498301
ROWS=[(13,4),(30941,150)]
TARGETS={'4','6','12','16','18'}


def verify(path):
    # Rebuild the frozen stock split without consulting evolving aggregate credit.
    P=F['BASE']; d,_=P['domain'](30941);_,rem=P['history'](d)
    req(150 in rem and not (H.parents[1]/'Certificates'/'F150.v22').exists(),'invalid historical residual')
    old,h0=load(H.parent/'Receipt.json'); s=C.State(ROWS)
    req(C.pc.prime64(Q) and s.D%Q==0,'invalid first child pivot')
    ds,t=child_domain(ROWS,BAD,Q)
    req(t<=old['bare_tail'] and list(map(int,ds))==old['domain'],'first child domain drift')
    stock={}
    for a in sorted(F['ACCEPTED']):
        reg=P['load_registry'](H.parent/'Registry.json') if a==40 else None
        z=P['Verify'].verify_summary(P['seed'](30941,150)+f'exact {Q} {a}\n',
                (H.parent/f'A{a}.v22').read_text(encoding='ascii'),registry=reg,collect_open=False)
        req(z.proved and not z.open_leaves,'invalid inherited stock leaf')
        stock[a]=z.closed_leaves
    req(sorted(set(map(int,ds))-stock.keys())==old['remaining'] and [list(p) for p in sorted(stock.items())]==old['closures'],
        'inherited residual drift')
    obj,h=load(path);req(set(obj)=={'cases','ecpp'} and type(obj['cases']) is dict and obj['cases'].keys()<=TARGETS,
        'invalid scope')
    pr=PrimeRegistry(obj['ecpp']);used=set()
    def prove(p):
        if p>=2**64:used.add(p)
        return pr(p)
    def walk(rows,n,depth=0):
        req(type(n) is dict and depth<4,'invalid split node')
        s=C.State(rows)
        if set(n)=={'pivot','cases'}:
            q,x=n['pivot'],n['cases']
            req(type(q) is int and q>2 and q not in s.rows and q not in s.bad and s.D%q==0 and prove(q),'nonforced pivot')
            dd,tail=child_domain(rows,BAD,q); pp=C.valuation(s.D,q)
            req(s.X*s.D*q**max(0,tail-1-pp)<=B<s.X*s.D*q**max(0,tail-pp),'invalid bare tail')
            req(type(x) is dict and x.keys()<=dd.keys(),'out-of-domain exact child')
            children={k:walk(dd[k],x[k],depth+1) for k in sorted(x,key=int)}
            rem=[int(k) for k in dd if k not in children or not children[k]['closed']]
            return {'pivot':q,'prepaid':pp,'tail':tail,'domain':list(map(int,dd)),'remaining':rem,'children':children,'closed':not rem}
        req(set(n)=={'roots','owners','head'},'invalid forest node')
        rt,ed,head=(n[k] for k in ('roots','owners','head'))
        C.validate_forest(s,rt,ed,head,prove)
        a=C.Forest(s,rt,ed,head).lower()[0];b=exact_absence_bound(rows,rt,ed,head,BAD,B)
        req(a==b and a>B,'non-strict or inconsistent forest')
        return {'floor':len(str(a))-1,'roots':len(rt),'owners':len(ed),'closed':True}
    children={e:walk(ds[e],obj['cases'][e]) for e in sorted(obj['cases'],key=int)}
    req(used==pr.subjects,'unused ECPP')
    new=[int(k) for k,n in children.items() if n['closed']]
    return {'key':[13,4],'first':150,'inherited_sha256':h0,'packet_sha256':h,'children':children,'new_exact':new,
            'remaining':sorted(set(old['remaining'])-set(new)),'new_complete':[],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    o=verify(H/'Packet.json');req(o==load(H/'Receipt.json')[0],'pinned replay differs');print(json.dumps(o,indent=2))

if __name__=='__main__':main()
