"""Typed lower x4 child increments for Q4 and Q8."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowOwner import run as owner
from X4LowFourEuler import run as four_euler
from X4LowEightEuler import run as eight_euler

def run(cold):
    p=Path(__file__).resolve().parent
    def read(f,fn):
        r=json.loads((p/f).read_bytes());assert not cold or r==fn();return r
    b=json.loads((p/'X4SexticThreeReceipt.json').read_bytes());assert b['sextic_remaining']==[2,4,8] and b['sextic_owner']==25439
    out={}
    for h,blocks in ((4,((8,13,16,18,20,21,22,25,26),(10,),(12,))),(8,((10,13,16,18,21,22,25,28,30,33),))):
        sc=b['scope']+[25439,h];z=[read(f'X4LowOwner{h}'+('Upper' if len(j)>1 else f'H{j[0]}')+'Receipt.json',lambda:owner(h,list(j))) for j in blocks];u=z[0]['owner'];live=z[0]['live'];cut=[]
        for j,r in zip(blocks,z):
            assert (r['scope'],r['owner'],r['live'],r['new_original_exclusions'])==(sc,u,live,[])
            assert j==tuple(x['height'] for x in r['results']) and all(x['closed'] and x['scope']==sc+[u,x['height']] for x in r['results']);cut.extend(j)
        r=read(f'X4Low{"Four" if h==4 else "Eight"}EulerReceipt.json',four_euler if h==4 else eight_euler)
        assert r['scope']==sc+[u,1] and r['closed'] and r['new_original_exclusions']==[];cut.append(1)
        assert set(cut)<=set(live) and len(set(cut))==len(cut);out[str(h)]=dict(owner=u,scope=sc,initial=live,cut=sorted(cut),remaining=sorted(set(live)-set(cut)))
    assert out['4']['remaining']==[2,6] and out['8']['remaining']==[6,12]
    return dict(scope=b['scope'],sextic_owner=25439,sextic_remaining=[2,4,8],branches=out,new_original_exclusions=[],cold=cold,key=[19,30],budget_exponent=2400)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.cold)
 if a.check:assert dict(z,cold=False)==json.loads(Path(__file__).with_name('X4LowFourEightReceipt.json').read_bytes())
 print(json.dumps(z,sort_keys=True))
