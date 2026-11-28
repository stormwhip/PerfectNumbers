import gzip,json,sys,collections
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import audit7x34_lib as L
P=((31,2),); BANS=(19,7,11); q=331
A=L.sigma(31,2); print('sigma(31^2)=',A,'=3*331?',A==3*331)
print('331 prime',L.prime64(331),'3 prime',L.prime64(3),'v331',L.vp(A,331))
cases,tail=L.child_domain(P,BANS,q)
live=sorted(int(f) for f in cases)
print('domain',len(cases),'tail',tail,'max',max(live))
print('live',live[:12],'...',live[-8:])
print('all even?',all(f%2==0 for f in live))
res=[4,6,130,150,172,178,192,222,240,250,280,282]
print('residual subset of domain',all(f in live for f in res))
# packet closed sets
T=Path('Research/AstraFinalAfternoon2400/ThirtyOne')
for name in ('Certificate2More.json.gz','Certificate2Followup131.json.gz'):
    d=json.loads(gzip.decompress((T/name).read_bytes()))
    closed=[f for f,n in d['cases'].items() if n is not None]
    nulls=[f for f,n in d['cases'].items() if n is None]
    print(name,'closed',len(closed),'nulls',sorted(map(int,nulls)))
    # node type counts + price/leaf rows
    def walk(f,node):
        if node is None: return
        if node['type'] in ('price2_316','price2_400'):
            print(' analytic leaf',node,'at row',d['cases'][f] if False else f)
        if node['type']=='split':
            for k,v in node['cases'].items(): walk(k,v)
    for f,n in d['cases'].items(): walk(f,n)
