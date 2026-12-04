"""Conservative independent follow-on binding after the frozen January extension."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from JanuaryTypedExtension import run as base
from SquareFarExtension import run as far
from X4SquarePacket import read


def run(cold):
    b=base(False);x4,x8=b['x4'],b['x8'];f=far(False)
    d=read('X4DecicReceipt.json','X4Decic.py',[],cold);assert d['scope']==x4['original_scope']+[x4['owner'],10] and d['closed'] and d['open']==[]
    a=[];closed=[]
    for r in f['residual_scopes']:
        y=r['pair'][1];z=read(f'X4SquareSecondOwner{y}Receipt.json','X4SquareSecondOwner.py',[str(y)],cold);S=r['scope'];assert z['scope']==S
        O=z['owner'];assert O==1899740815646171396461 and z['open']==[w['height'] for w in z['results'] if not w['closed']]
        assert all(w['scope']==S+[O,w['height']] for w in z['results'])
        if y==6:
            assert z['closed'] and z['open']==[];closed.append(r['pair']);continue
        assert y==2 and z['open']==[2,6]
        q=read('X4SquareThirdOwnerReceipt.json','X4SquareThirdOwner.py',[],cold);assert q['scope']==S+[O,2] and q['closed'] and q['open']==[]
        a.append(dict(pair=r['pair'],scope=S+[O,6]))
    assert len(a)==1 and f['closed_pairs']==[[2,8]] and closed==[[2,6]]
    r8=x8['original_scope']+[x8['owner'],6]
    p=read('X8SexticMoreReceipt.json','X8SexticMore.py',[],cold);q=read('X8SexticEcppReceipt.json','X8SexticEcpp.py',[],cold)
    h=x8['sextic_remaining'];cuts=[]
    for z in (p,q):
        assert z['scope']==r8 and z['owner']==x8['sextic_owner'] and z['live']==h
        t=[w['height'] for w in z['results'] if w['closed']];assert t==z['closed_heights'] and set(t)<=set(h)
        assert all(w['scope']==r8+[z['owner'],w['height']] for w in z['results'])
        h=[e for e in h if e not in t];assert h==z['open'];cuts.extend(t)
    assert cuts==[66,26,36] and len(h)==17
    return dict(key=b['key'],budget_exponent=b['budget_exponent'],cold=cold,new_original_exclusions=[],
        x4=dict(original_scope=x4['original_scope'],owner=x4['owner'],additional_closed_primary=[10],remaining_primary=[2,6],square_closed_pairs=[[2,6],[2,8]],square_residual_scopes=a),
        x8=dict(original_scope=x8['original_scope'],owner=x8['owner'],remaining_primary=[6],sextic_owner=x8['sextic_owner'],sextic_extra_closed=sorted(cuts),sextic_remaining=h))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('TypedExtensionFollowOnReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
