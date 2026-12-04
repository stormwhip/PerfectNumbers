"""Keyed fixed-Euler x8 subtree binder. It does not close the original triple."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import subprocess
from X8Further import P,Q,OWNER,NEXT


def cold(f,*args):
    return json.loads(subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(f),*args],stdout=subprocess.PIPE,check=True).stdout)

HERE=Path(__file__).resolve().parent
R=1314825435597615274913540679176170005577
ROOT=[2,6,2,719850697,8]
FIXED=ROOT+[R,1]


def run(replay):
    def read(name,script,args):
        q=json.loads((HERE/name).read_bytes())
        if replay:assert cold(HERE/script,*map(str,args),'--check')==q
        return q
    z=read('X8SplitReceipt.json','Scout.py',[8]);assert z['scope']==ROOT and z['owner']==R and z['open']==[1,4,6]
    z=read('X8EulerLevel1Receipt.json','X8Axis.py',[1]);assert z['scope']==FIXED and z['owner']==P and z['open']==[2,6,8,10,12]
    def upper(h,expected):
        z=read(f'X8Upper{h}Receipt.json','X8Upper.py',[h]);assert z['scope']==FIXED+[P,h] and z['owner']==OWNER and z['open']==expected
    for h,expected in ((8,[]),(10,[]),(12,[]),(2,[2,8,10,12]),(6,[2,8])):upper(h,expected)
    def further(h,e,expected):
        z=read(f'X8Further{h}x{e}Receipt.json','X8Further.py',[h,e]);assert z['scope']==FIXED+[P,h,OWNER,e] and z['owner']==NEXT[e] and z['open']==expected
    further(2,10,[]);further(2,12,[]);further(6,8,[])
    further(2,8,[2]);s=FIXED+[P,2,OWNER,8,NEXT[8],2]
    z=read('X8Terminal2x8x2Receipt.json','X8Terminal.py',[2,8,2]);assert z['scope']==s and z['owner']==Q and z['open']==[2]
    z=read('X8OcticEndReceipt.json','X8OcticEnd.py',[]);assert z['scope']==s+[Q,2] and z['price']['closed']
    further(2,2,[2,6,8,10,12]);s=FIXED+[P,2,OWNER,2,NEXT[2]]
    for j in (2,6,8,10,12):
        z=read(f'X8SquareAxis{j}Receipt.json','X8SquareAxis.py',[j]);assert z['scope']==s+[j] and z['owner']==Q and z['open']==([2,4] if j==2 else [])
    z=read('X8SquareEnd4Receipt.json','X8SquareEnd.py',[4]);assert z['scope']==s+[2,Q,4] and z['proof']['closed']
    z=read('X8SquareEnd2Receipt.json','X8SquareEnd.py',[2]);assert z['scope']==s+[2,Q,2] and z['open']==[]
    further(6,2,[2,6,8,10]);s=FIXED+[P,6,OWNER,2]
    z=read('X8Terminal6x2x6Receipt.json','X8Terminal.py',[6,2,6]);assert z['scope']==s+[NEXT[2],6] and z['open']==[]
    z=read('X8SexticEndReceipt.json','X8SexticEnd.py',[]);assert z['scope']==s and [x['scope'] for x in z['exclusions']]==[s+[NEXT[2],j] for j in (8,10)] and all(x['proof']['closed'] for x in z['exclusions'])
    z=read('X8Terminal6x2x2Receipt.json','X8Terminal.py',[6,2,2]);assert z['scope']==s+[NEXT[2],2] and z['open']==[2,4,6,8,10]
    return dict(scope=ROOT,cold=replay,status='OPEN',new_original_exclusions=[],fixed_euler_closed_heights=[2,8,10,12],
                fixed_euler_open=[dict(scope=z['scope'],owner=z['owner'],heights=z['open'])],primary_remaining=[1,4,6])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.cold),sort_keys=True))
