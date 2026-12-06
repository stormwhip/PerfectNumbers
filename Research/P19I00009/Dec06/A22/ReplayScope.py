"""Bind the two historical checkpoint complements, without touching other scopes."""
import argparse,json,subprocess,sys,time
from pathlib import Path
from itertools import product
HERE=Path(__file__).resolve().parent
P=HERE.parents[1];A=P/'Continuation'/'A'
FROZEN=json.loads((P/'LocalFrontier.json').read_bytes())['refined_cells']['2,6']['nested']['scopes']

def read(p):return json.loads(p.read_bytes())
def run(path,*args):
    start=time.monotonic()
    z=json.loads(subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],stdout=subprocess.PIPE,check=True).stdout)
    print(path.name,*args,round(time.monotonic()-start,2),'s',file=sys.stderr,flush=True)
    return z

def anchor(cold):
    d=FROZEN['22,47,2'];q,=d['partitions'];s=q['scope'];assert s==[2,6,22,47,2]
    base=read(A/'Anchor22X2SplitReceipt.json')
    if cold:
        b,=run(A/'Partial.py','--cold','a22x2')['partial'];assert b['remaining']==base['open']
        cuts=run(A/'H6RootAxisCuts.py','22','2')
        # Generic H6Parent does not bake in A22Low's extra local ban on 7.
        # Its relaxed partition is only used to replay exclusions in A22Low's narrower domain.
        assert set(base['live'])<=set(cuts['split']['spectrum'])
        assert cuts['split']['owner']==61 and cuts['excluded']==q['additional_closed']
        assert [v['scope'] for v in cuts['leaves'] if v['closed']]==[s+[61,e] for e in cuts['excluded']]
    assert (base['scope'],base['owner'],base['live'])==(s,q['owner'],q['live'])
    assert set(base['results'])==set(map(str,base['live']))
    assert [k for k in base['live'] if not base['results'][str(k)]['closed']]==base['open']
    assert set(q['additional_closed'])<=set(base['open'])
    r=sorted(set(base['open'])-set(q['additional_closed']));assert r==q['open']==d['remaining']
    return dict(scope=s,owner=q['owner'],raw_heights=len(base['live']),intermediate_heights=len(base['open']),remaining=r)

def x4(cold,full):
    d=FROZEN['2,719850697,4'];q,=d['partitions'];s=q['scope'];p=q['owner'];assert s==[2,6,2,719850697,4]
    base=read(A/'X4SplitReceipt.json');assert (base['scope'],base['owner'],base['live'],base['open'])==(s,p,q['live'],q['open'])
    if cold:
        b,=run(A/'Partial.py','--cold','a2x4')['partial'];assert b['remaining']==[2,6,8,10]
    assert all(k[:6]==s+[p] for k in d['closed_descendants']);assert sorted(set(base['open'])-{x[-1] for x in d['closed_descendants']})==d['remaining']==[6]
    child=d['sextic_owner'];assert child['open']==[2] and int(child['owner'])==25439
    p2=child['owner=2'];j=p2['joint'];a,b=map(int,j['owners']);ss=s+[p,6,25439,2]
    low=run(A/'X4Q2JointThin.py','--cold','--check') if cold else read(A/'X4Q2JointThinReceipt.json')
    assert low['scope']==ss and low['owners']==[a,b] and low['heights']==[p2['axes'][str(t)]['open'] for t in [a,b]]
    assert set(map(tuple,low['remaining']))==set(product(*low['heights']))-set(map(tuple,low['cut']))
    if cold:
        upper=run(A/'X4JointPrices.py');twelve=run(A/'X4TwelveAxis.py')
        assert upper['scope']==ss and upper['owners']==[a,b] and [k['scope'] for k in upper['leaves'] if k['closed']]==[ss+[a,e,b,k] for e,k in upper['excluded']]
        assert twelve['scope']==ss+[a,12] and all(z['scope']==ss+[a,12,b,z['scope'][-1]] for z in twelve['rows'])
        cut=low['cut']+upper['excluded']+[[12,z['scope'][-1]] for z in twelve['rows'] if z['closed']]
        assert sorted(cut)==j['closed'] and {str(z['scope'][-1]):z['split'] for z in twelve['rows'] if not z['closed']}==j['twelve_subaxes']
    by10=p2['axes'][str(a)]['owner=10'];z=read(A/'X4Q2TenReceipt.json')
    if full:
        assert cold
        assert run(A/'X4Q2Ten.py','--check')==z
    assert z['scope']==ss+[a,10] and z['owner']==int(by10['owner']) and z['remaining']==by10['open']==[6]
    assert [v['height'] for v in z['results'] if v['closed']]==by10['closed']
    r=sorted(set(product(*low['heights']))-set(map(tuple,j['closed'])));assert list(map(list,r))==j['remaining']
    leaves=[]
    for e,k in r:
        x=ss+[a,e,b,k]
        if e==10:leaves.append(x+[z['owner'],6])
        elif e==12:
            d12=j['twelve_subaxes'][str(k)];leaves.extend(x+[d12['owner'],v] for v in d12['spectrum'])
        else:leaves.append(x)
    assert len(leaves)==len(set(map(tuple,leaves)))==61
    return dict(scope=s,base_checkpoint_open=base['open'],nested_scope=ss,remaining_pairs=r,remaining_scopes=leaves)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cold',action='store_true');p.add_argument('--ten',action='store_true');p.add_argument('--scope',choices=['both','anchor','x4'],default='both');a=p.parse_args()
    z={}; assert __debug__
    if a.scope in ('both','anchor'):z['anchor']=anchor(a.cold)
    if a.scope in ('both','x4'):z['x4']=x4(a.cold,a.ten)
    print(json.dumps(dict(z,status='OPEN',cold=a.cold,ten_replayed=a.ten),sort_keys=True))
