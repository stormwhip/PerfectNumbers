"""Checkpoint a complete exact order-masked window; compare or cold-replay possible."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Emitter48Plan import necessary_masks
from Exterior48Checkpoint import atomic, digest, RECEIPT
SOURCE=H/'Exterior48WindowsMasked.cpp'


def run(a):
    assert __debug__ and 1<=a.tile<=1_000_001 and (a.max_new is None or a.max_new>=0)
    assert not a.cold or a.max_new is None
    k=tuple(map(int,a.coord.split(':')))
    mask=necessary_masks()[k]
    all_windows=json.loads(RECEIPT.read_bytes())['windows']
    by={(j,v):(int(lo),int(hi)) for j,v,lo,hi in all_windows}
    lo,hi=by[k]
    previous=json.loads((H/'Exterior48ReserveReceipt.json').read_bytes())['with_parity']
    assert json.loads(RECEIPT.read_bytes())['parity']==[10000000001,1,10000000001]
    outer={(j,v):(int(lo),int(hi)) for j,v,lo,hi in previous['windows']}
    a0,b0=outer[k]
    assert a0<=lo<=hi<=b0
    if a.cold:
        subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/'Exterior48CycloReserve.py'),
                        '--gmp-bound','10000000001','--compare',str(RECEIPT)],stdout=subprocess.DEVNULL,check=True)
    key={'scope':list(k),'window':[str(lo),str(hi)],'tile':a.tile,
         'mask':list(mask),'kernel':digest(SOURCE),'plan':digest(H/'Emitter48Plan.py'),
         'windows':digest(RECEIPT)}
    if a.checkpoint.exists():
        state=json.loads(a.checkpoint.read_bytes());assert state['key']==key
    else:state={'key':key,'tiles':{}}
    seen=set(); completed=0; exe=None
    with TemporaryDirectory(prefix='h48-mask-') as tmp:
        for start in range(lo,hi+1,2*a.tile):
            end=min(hi,start+2*(a.tile-1)); label=str(start); seen.add(label)
            if label in state['tiles'] and not a.cold:continue
            if a.max_new is not None and completed>=a.max_new:
                return {'scope':k,'status':'INCOMPLETE','done_tiles':len(state['tiles'])}
            if exe is None:
                exe=Path(tmp)/'window'
                subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra',str(SOURCE),'-lgmpxx','-lgmp','-o',str(exe)],check=True)
            row=tuple(map(int,subprocess.check_output([str(exe)],
                          input=' '.join(map(str,(*k,start,end,*mask)))+'\n',text=True).split()))
            assert len(row)==7 and row[:3]==(*k,(end-start)//2+1)
            assert 0<=row[3]<=row[2] and 0<=row[4]<=row[3] and 0<=row[5]+row[6]<=row[4]
            if label in state['tiles']:assert list(row)==state['tiles'][label]
            state['tiles'][label]=list(row); completed+=1; atomic(a.checkpoint,state)
            print('tile',*k,start,end,*row[2:],flush=True)
    assert seen==state['tiles'].keys()
    total=[sum(row[i] for row in state['tiles'].values()) for i in range(2,7)]
    assert total[0]==(hi-lo)//2+1
    return {'scope':k,'status':'CLOSED' if total[-2:]==[0,0] and a.cold else 'REPLAY_REQUIRED' if total[-2:]==[0,0] else 'OPEN',
            'cold':a.cold,'tiles':len(seen),'totals':total}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('coord',help='j:v');p.add_argument('checkpoint',type=Path)
    p.add_argument('--tile',type=int,default=100_000);p.add_argument('--max-new',type=int)
    p.add_argument('--cold',action='store_true');a=p.parse_args()
    print(json.dumps(run(a)),flush=True)
