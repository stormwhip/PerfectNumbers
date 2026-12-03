"""Cold replay the exact second-pivot split inside (13,4):168:6."""
import json,runpy,sys
from hashlib import sha256
from math import prod
from pathlib import Path
H=Path(__file__).resolve().parent
R=H.parents[3]
UP=runpy.run_path(str(H.parent/'Replay.py'))
sys.path.insert(0,str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'))
from Recheck import C,B,child_domain,exact_absence_bound
from BigPrime import PrimeRegistry

P=587062252516880486410662191647
T=10068227440673533
ROWS=[(13,4),(30941,168),(P,6)]
BAD=(19,7,11,31)


def req(ok,message):
    if not ok:raise ValueError(message)


def load(path):
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    def unique(items):
        d={}
        for k,v in items:
            req(k not in d,'duplicate JSON field');d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique),sha256(raw).hexdigest()


def inherited_first_split():
    # Check the frozen local evidence, not the evolving Root1304 receipt that
    # may consume our result. The scope must survive a subsequent union update.
    parent=UP['PARENT']; val=UP['V']; axis=30941
    first_domain,_=parent['domain'](axis)
    _,historical_open=parent['history'](first_domain)
    req(168 in historical_open and UP['PIVOT']==P,'first fiber outside frozen historical residual')
    seed=parent['seed'](axis,168)
    bound,base=val._seed(seed); a=val._arithmetic(base)
    old_registry=parent['load_registry'](H.parent/'Registry.json')
    prepaid=val._vp(a.d,P)[0]
    req(old_registry(P) and P%4==3 and prepaid==1 and
        a.x*a.d*P**(30-prepaid)<=bound<a.x*a.d*P**(31-prepaid),
        'invalid inherited forced pivot or size tail')
    states=list(val._split(base,a,P,bound))
    req([dict(x.exact)[P] for x in states]==list(range(2,31,2)),'inherited exact domain drift')
    direct=[]; stock=[]; remain=[]
    for st in states:
        e=dict(st.exact)[P]; s=val._arithmetic(st)
        if s.conflict or s.x*s.d>bound or s.sigma>2*s.x:
            direct.append(e)
        elif e in (10,12):
            tree=(H.parent/f'E{e}.v22').read_text(encoding='ascii')
            proof=val.verify_summary(seed+f'exact {P} {e}\n',tree,registry=old_registry,collect_open=False)
            req(proof.proved and not proof.open_leaves and proof.operators=={'cyclo-return':1},'invalid inherited stock proof')
            stock.append(e)
        else:
            remain.append(e)
    inherited={'key':[13,4],'first':168,'pivot':P,'strict_even_tail':32,
               'direct':direct,'stock_verified':stock,'remaining':remain,'whole_first_closed':False}
    old,old_hash=load(H.parent/'Receipt.json')
    req(inherited==old and len(direct)==12 and stock==[10,12] and remain==[6],
        'unexpected inherited exact partition')
    return inherited,old_hash


def verify(path):
    inherited,old_hash=inherited_first_split()
    d,digest=load(path)
    req(type(d) is dict and set(d)=={'pivot','cases','ecpp'} and d['pivot']==T,'unexpected split packet')
    r=PrimeRegistry(d['ecpp']); used=set()
    def prime(p):
        if p>=2**64:used.add(p)
        return r(p)
    st=C.State(ROWS)
    req(st.bad==BAD and not st.conflict and T not in st.rows and st.D % T==0 and prime(T),'split pivot not certified forced')
    ds,tail=child_domain(ROWS,BAD,T); cs=d['cases']
    prepaid=C.valuation(st.D,T)
    req(prepaid==1 and st.X*st.D*T**(tail-1-prepaid)<=B<st.X*st.D*T**(tail-prepaid),
        'second pivot bare-size cap did not account for prepaid power')
    req(type(cs) is dict and cs and cs.keys()<=ds.keys(),'invalid exact split values')
    def walk(rows,node,depth=0):
        req(type(node) is dict and depth<4,'invalid leaf or nested depth')
        s=C.State(rows)
        if set(node)=={'abundance'}:
            ps=node['abundance']
            req(type(ps) is list and ps and all(type(p) is int and p>2 and prime(p) and p not in s.rows
                and p not in s.bad and s.D%p==0 for p in ps) and len(set(ps))==len(ps),'invalid minimum-abundance atoms')
            minima=[(p,C.valuation(s.D,p)) for p in ps]; atoms=rows+minima
            n=prod(C.sigma(p,e) for p,e in atoms); m=prod(p**e for p,e in atoms)
            req(n>2*m,'minimum abundancy is not strict')
            return {'abundance_minima':{str(p):e for p,e in minima},'excess_floor_billionths':(n-2*m)*10**9//m}
        if set(node)=={'pivot','cases'}:
            q,x=node['pivot'],node['cases']
            req(type(q) is int and q>2 and q not in s.rows and q not in s.bad and s.D%q==0 and prime(q),'uncertified nested pivot')
            sub,t=child_domain(rows,BAD,q)
            req(type(x) is dict and x.keys()==sub.keys(),'nested split omits exact descendant')
            return {'pivot':q,'tail':t,'children':{k:walk(sub[k],x[k],depth+1) for k in sorted(x,key=int)}}
        req(set(node)=={'roots','owners','head'},'unexpected forest fields')
        rt,ed,h=(node[k] for k in ('roots','owners','head'))
        req(type(rt) is list and all(type(p) is int and p>2 for p in rt) and type(ed) is list
            and all(type(v) is list and len(v)==2 and all(type(p) is int and p>2 for p in v) for v in ed),'malformed forest')
        C.validate_forest(s,rt,ed,h,prime)
        a=C.Forest(s,rt,ed,h).lower()[0]; b=exact_absence_bound(rows,rt,ed,h,BAD,B)
        req(a==b and a>B,'forest recurrences must agree strictly above bound')
        return {'floor':len(str(a))-1,'roots':len(rt),'owners':len(ed)}
    leaves={k:walk(ds[k],cs[k]) for k in sorted(cs,key=int)}
    req(used==r.subjects,'unused ECPP subject')
    remain=sorted(map(int,ds.keys()-cs.keys()))
    return {'scope':[13,4,168,6],'inherited_sha256':old_hash,'packet_sha256':digest,'pivot':T,
            'inherited_direct':inherited['direct'],'inherited_stock_verified':inherited['stock_verified'],
            'domain':list(map(int,ds)), 'bare_tail':tail,'prepaid_powers':prepaid,'leaves':leaves,'remaining':remain,
            'new_complete':[168] if not remain else [],'key_closed':False,'shards_claimed':0}


def main():
    if not __debug__:raise SystemExit('do not use -O')
    sys.set_int_max_str_digits(0)
    out=verify(H/'Split.json')
    req(out==load(H/'Receipt.json')[0],'cold replay differs from pinned receipt')
    print(json.dumps(out,indent=2))


if __name__=='__main__':main()
