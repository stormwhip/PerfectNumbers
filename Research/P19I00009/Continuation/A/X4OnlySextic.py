"""The sole outstanding x4 primary sextic descendant, without original credit."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from TypedExtensionFollowOn import run as parent
from X4SquarePacket import read


def run(cold):
    h=parent(False);x=h['x4'];s=x['original_scope'];p=x['owner'];a=x['square_residual_scopes'];assert x['remaining_primary']==[2,6] and len(a)==1
    G=Path(__file__).resolve().parent;name='X4SquareLastReceipt.json';t=[1,2,4,5,8,9,10,12]
    z=read(name,'X4SquareLast.py',[str(k) for k in t],False)
    if cold:
        import subprocess
        y=json.loads(subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(G/'X4SquareLast.py'),*map(str,t),'--check',str(G/name)],stdout=subprocess.PIPE,check=True).stdout);assert y==z
    assert z['scope']==a[0]['scope'] and z['owner']==1879932123748085827075237 and z['live']==t and z['open']==[]
    assert [r['height'] for r in z['results']]==t and all(r['scope']==z['scope']+[z['owner'],r['height']] and r['closed'] for r in z['results'])
    a=read('X4SexticGridReceipt.json','X4SexticGrid.py',[],cold);b=read('X4SexticHighReceipt.json','X4SexticHigh.py',[],cold)
    assert a['scope']==b['scope']==s+[p,6] and a['owner']==b['owner']==25439 and a['open']==b['live']
    assert b['closed_heights']==[r['height'] for r in b['results'] if r['closed']] and all(r['scope']==b['scope']+[b['owner'],r['height']] for r in b['results'])
    assert b['open']==[e for e in b['live'] if e not in b['closed_heights']] and [len(a['results']),len(a['open']),len(b['open'])]==[54,40,21]
    return dict(key=h['key'],budget_exponent=h['budget_exponent'],scope=s,owner=p,cold=cold,new_original_exclusions=[],additional_primary_closed=[2],remaining_primary=[6],sextic_owner=b['owner'],sextic_remaining=b['open'],sextic_counts=[54,40,21])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
    if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4OnlySexticReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
