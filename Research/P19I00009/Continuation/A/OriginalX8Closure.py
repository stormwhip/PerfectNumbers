"""Credit exactly original (2,719850697,8) after its complete typed partition."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from JanuaryTypedExtension import run as primary
from X8SexticLastPair import run as upper
from X4SquarePacket import read

ROOT=[2,6,2,719850697,8]


def run(cold):
    p=primary(False)['x8'];s=upper(False);P=p['owner'];Q=s['sextic_owner'];assert p['original_scope']==ROOT and s['scope']==ROOT+[P,6] and s['sextic_remaining']==[2]
    a=read('X8SplitReceipt.json','Scout.py',['8'],False);assert a['scope']==ROOT and a['owner']==P and a['open']==[1,4,6]
    assert list(map(int,a['results']))==a['live'] and [e for e in a['live'] if not a['results'][str(e)]['closed']]==a['open']
    assert p['closed_primary']==[1,4] and p['remaining_primary']==[6] and p['sextic_owner']==Q
    z=read('X8LastOwnerReceipt.json','X8LastOwner.py',[],cold);assert z['scope']==s['scope']+[Q,2] and z['closed'] and z['remaining']==[] and z['new_original_exclusions']==[]
    U=z['owner'];assert U==153531434758538028604889 and z['live']==[2,8,10,12,16]==[r['height'] for r in z['results']]
    assert all(r['closed'] and r['scope']==z['scope']+[U,r['height']] for r in z['results'])
    orig=[ROOT[2],ROOT[3],ROOT[4]];old=json.loads((Path(__file__).resolve().parents[2]/'Coverage.json').read_bytes());assert old['key']==[19,30] and orig in old['h6_triples_remaining']
    return dict(key=s['key'],budget_exponent=s['budget_exponent'],cold=cold,scope=ROOT,original_triple=orig,closed=True,
                primary_owner=P,primary_live=a['live'],primary_remaining=[],sextic_owner=Q,sextic_remaining=[],terminal_owner=U,terminal_live=z['live'],new_original_exclusions=[orig])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('OriginalX8ClosureReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
