"""Exact keyed x4-square packet: paid grids and geometry; no original credit."""
import argparse,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from X4Local import P,Q
ROOT=[2,6,2,719850697,4]
R=23280019128724694477380389391
S=ROOT+[R,2]


def read(name,script,args,cold):
    z=json.loads((HERE/name).read_bytes())
    if cold:
        p=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/script),*args,'--check'],stdout=subprocess.PIPE,check=True)
        assert json.loads(p.stdout)==z
    return z


def run(cold):
    x=read('X4SplitReceipt.json','Scout.py',['4'],cold);assert x['scope']==ROOT and x['owner']==R and x['open']==[2,6,8,10,12]
    z=read('X4LocalReceipt.json','X4Local.py',[],cold);assert z['scope']==S
    g=read('X4GridReceipt.json','X4Grid.py',[],cold);assert g['scope']==S and g['axes']==[P,Q] and g['shape']==[5,9] and len(g['open'])==19
    p=read('X4ParityGridReceipt.json','X4ParityGrid.py',[],cold);assert p['scope']==S and p['live']==g['open'] and len(p['open'])==14
    k=read('X4JointTailReceipt.json','X4JointTail.py',[],cold);assert k['scope']==S and k['axes']==[P,Q] and k['live']==p['open'] and len(k['open'])==6
    rema={tuple(h) for h in k['open']}
    for h in ((12,2),(16,2),(2,10)):
        n,m=map(str,h);z=read(f'X4GridGeometry{n}x{m}Receipt.json','X4GridGeometry.py',[n,m],cold)
        assert z['scope']==S+[P,h[0],Q,h[1]] and z['ready'] and z['closed']
        assert all(not(s['guarded'] or s['oversize'] or s['divisors']) for s in z['scans'])
        rema.remove(h)
    return dict(scope=S,cold=cold,status='OPEN',owner_axes=[P,Q],remaining_pairs=sorted(rema),new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');a=p.parse_args();print(json.dumps(run(a.cold),sort_keys=True))
