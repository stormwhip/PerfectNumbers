"""Type-safe composition of independently replayable December A refinements.

Default mode binds frozen receipts only. --cold reruns the constituent proof
scripts and requires exact equality. A closed descendant never credits an
original triple here; both original x4 and x8 tuples remain open.
"""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SquarePacket import run as square, read, P,Q, ROOT as R4,R as P4,S
from X4OcticPacket import run as octic
from X4DeepOwners import AXES
from X8FixedComplete import run as x8fixed
from X8QuarticPacket import run as x8quartic, ROOT as R8,M as P8
from X8PrimarySexticPacket import run as x8sextic


def run(cold):
    f=x8fixed(cold);q=x8quartic(cold);s=x8sextic(cold);cr=[f['scope'][6],q['scope'][6]]
    assert f['closed'] and q['closed'] and cr==[1,4] and all(z['scope'][:6]==R8+[P8] for z in (f,q,s)) and s['scope'][6]==6
    assert len(s['open'])==20 and s['owner']==3389
    h=read('X8PrimarySexticReceipt.json','X8PrimarySextic.py',[],False);assert h['scope']==s['scope'] and h['owner']==s['owner'] and len(h['results'])==46 and len(h['open'])==32
    a=square(cold);o=octic(cold);assert a['scope']==S and o['scope']==R4+[P4,8] and o['closed'] and a['owner_axes']==[P,Q]
    z=read('X4Upper12Receipt.json','X4Upper.py',['12'],False)
    assert z['scope']==R4+[P4,12] and z['closed'] and z['ready']
    parent=read('X4SplitReceipt.json','Scout.py',['4'],False)
    assert parent['scope']==R4 and parent['owner']==P4 and parent['open']==[2,6,8,10,12]
    assert [tuple(h) for h in a['remaining_pairs']]==list(AXES)
    rows=[]
    for ij in a['remaining_pairs']:
        ij=list(ij);i,j=ij;owner=AXES[i,j];sc=S+[P,i,Q,j]
        d=read(f'X4DeepOwners{i}x{j}Receipt.json','X4DeepOwners.py',list(map(str,ij)),cold)
        assert d['scope']==sc and d['owner']==owner and d['open']==[k for k in d['live'] if not d['results'][str(k)]['closed']]
        p=read(f'X4DeepPaid{j}Receipt.json','X4DeepPaid.py',[str(j)],cold);assert p['scope']==S and len(p['branches'])==1
        p=p['branches'][0];assert p['scope']==sc and p['owner']==owner and p['live']==d['open']
        assert [r['height'] for r in p['results']]==p['live'] and all(r['scope']==sc+[owner,r['height']] for r in p['results'])
        assert p['open']==[r['height'] for r in p['results'] if not r['closed']]==[4]
        rows.append(dict(pair=ij,scope=sc,owner=owner,initial_count=len(d['live']),owner_mask=d['open'],remaining_heights=p['open'],nested_far_heights=p['results'][0].get('far_heights',[])))
    return dict(key=[19,30],budget_exponent=2400,cold=cold,new_original_exclusions=[],
        x4=dict(original_scope=R4,owner=P4,closed_primary=[8],remaining_primary=[2,6,10],square_deep=rows),
        x8=dict(original_scope=R8,owner=P8,closed_primary=cr,remaining_primary=[6],sextic_owner=s['owner'],sextic_counts=[46,32,20],sextic_remaining=s['open']))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    f=Path(__file__).with_name('JanuaryTypedExtensionReceipt.json')
    if a.check:assert dict(z,cold=False)==json.loads(f.read_bytes())
    print(json.dumps(z,sort_keys=True))
