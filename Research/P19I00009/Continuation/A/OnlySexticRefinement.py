"""Bind cold exact 25439/3389 first sextic-only frontier refinements."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4OnlySextic import run as x4old
from TypedExtensionFollowOn import run as old
from X4SquarePacket import read


def run(cold):
    x4=x4old(False);x8=old(False)['x8'];r4=x4['scope']+[x4['owner'],6];q4=x4['sextic_owner']
    a=read('X4SexticMoreReceipt.json','X4SexticMore.py',[],cold);assert a['scope']==r4 and a['owner']==q4 and a['live']==x4['sextic_remaining'] and a['closed_heights']==[52]
    f=read('X4SexticFiftyReceipt.json','X4SexticFifty.py',[],cold);assert f['scope']==r4+[q4,50] and f['closed'] and 50 in a['open']
    assert a['open']==[k for k in a['live'] if k not in a['closed_heights']]
    r8=x8['original_scope']+[x8['owner'],6];q8=x8['sextic_owner'];cut=[]
    for k in (52,56,60):
        z=read(f'X8CommonOwner{k}Receipt.json','X8CommonOwner.py',[str(k)],cold);scope=r8+[q8,k];u=z['owner'];assert z['scope']==scope and u==9163816273 and k in x8['sextic_remaining']
        assert [r['height'] for r in z['results']]==z['live'] and z['open']==[r['height'] for r in z['results'] if not r['closed']]
        assert all(r['scope']==scope+[u,r['height']] for r in z['results'])
        if k==52:
            assert z['open']==[2];w=read('X8Common52EndReceipt.json','X8Common52End.py',[],cold)
            assert w['scope']==scope+[u,2] and w['owner']==865364749 and w['closed'] and w['open']==[]
            assert w['live']==[r['height'] for r in w['results']] and all(r['scope']==w['scope']+[w['owner'],r['height']] and r['closed'] for r in w['results'])
        else:assert z['closed'] and z['open']==[]
        cut.append(k)
    v4=[k for k in a['open'] if k!=50];v8=[k for k in x8['sextic_remaining'] if k not in cut];assert len(v4)==19 and len(v8)==14
    return dict(key=[19,30],budget_exponent=2400,cold=cold,new_original_exclusions=[],x4=dict(scope=r4,sextic_owner=q4,extra_closed=[50,52],sextic_remaining=v4),x8=dict(scope=r8,sextic_owner=q8,extra_closed=cut,sextic_remaining=v8))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('OnlySexticRefinementReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
