"""Bind frozen FAR proofs to x4 square roles without repeating base extension."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from JanuaryTypedExtension import run as base
from X4SquarePacket import read
from X4FarPacket import FAR


def run(cold):
    d=base(False)['x4'];S=d['original_scope']+[d['owner'],2];r=[];closed=[]
    for z in d['square_deep']:
        scope=z['scope']+[z['owner'],4];(i,j)=z['pair'];assert i==2 and z['remaining_heights']==[4]
        if j==2:r.append(dict(scope=scope,pair=[i,j]));continue
        assert j in (6,8)
        w=read(f'X4Far{j}Receipt.json','X4FarPacket.py',[str(j)],cold)
        assert w['scope']==scope and w['owner']==FAR and w['live']==z['nested_far_heights']==[1,2,5,6]
        assert w['live']==[y['height'] for y in w['results']] and all(y['scope']==scope+[FAR,y['height']] for y in w['results'])
        assert w['open']==[y['height'] for y in w['results'] if not y['closed']]
        if w['open']:r.extend(dict(scope=scope+[FAR,k],pair=[i,j]) for k in w['open'])
        else:closed.append([i,j])
    assert closed==[[2,8]] and [z['pair'] for z in r]==[[2,2],[2,6]] and r[1]['scope'][-2:]==[FAR,2]
    return dict(scope=S,cold=cold,closed_pairs=closed,residual_scopes=r,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('SquareFarExtensionReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
