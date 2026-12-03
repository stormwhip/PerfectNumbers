"""Resume a single frozen h48 multiplier window in bounded, individually checked tiles.

The checkpoint is a scheduling cache, not a proof: acceptance reruns all tiles
with --cold, comparing their complete results. Only FULL windows can close.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

H=Path(__file__).resolve().parent
SOURCE=H/'Exterior48Windows.cpp'
RECEIPT=H/'Exterior48Cyclo10BReceipt.json'


def clean(path):
    return path.read_bytes().replace(b'\r\n',b'\n')


def atomic(path,data):
    nxt=path.with_suffix(path.suffix+'.tmp')
    nxt.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n',encoding='ascii')
    nxt.replace(path)


def digest(path):return sha256(clean(path)).hexdigest()


def run(a):
    assert __debug__ and 1<=a.tile<=1_000_001 and (a.max_new is None or a.max_new>=0)
    assert not a.cold or a.max_new is None
    k=tuple(map(int,a.coord.split(':'))); assert len(k)==2
    receipt=json.loads(RECEIPT.read_bytes());assert receipt['remaining']==14
    by={(j,v):(int(lo),int(hi)) for j,v,lo,hi in receipt['windows']}
    lo,hi=by[k]
    if a.cold:
        subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/'Exterior48CycloReserve.py'),
                        '--gmp-bound','10000000001','--compare',str(RECEIPT)],stdout=subprocess.DEVNULL,check=True)
    key={'coord':list(k),'interval':[str(lo),str(hi)],'tile':a.tile,
         'kernel':digest(SOURCE),'windows':digest(RECEIPT)}
    if a.checkpoint.exists():
        state=json.loads(a.checkpoint.read_bytes());assert state['key']==key
    else:
        state={'key':key,'done':{}}
    exe=None; result=state['done']; keys=set(); completed=0
    j,v=k
    with TemporaryDirectory(prefix='p19-window-checkpoint-') as tmp:
        for start in range(lo,hi+1,2*a.tile):
            end=min(hi,start+2*(a.tile-1)); z=str(start); keys.add(z)
            if z in result and not a.cold:continue
            if a.max_new is not None and completed>=a.max_new:
                print(json.dumps({'scope':k,'status':'INCOMPLETE','completed_tiles':len(result)}),flush=True)
                return
            if exe is None:
                exe=Path(tmp)/'window'
                subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra',str(SOURCE),'-lgmpxx','-lgmp','-o',str(exe)],check=True)
            row=list(map(int,subprocess.check_output([str(exe)],input=f'{j} {v} {start} {end}\n',text=True).split()))
            assert row[:3]==[j,v,(end-start)//2+1] and len(row)==7
            assert 0<=row[3]<=row[2] and 0<=row[4]<=row[3] and 0<=row[5]+row[6]<=row[4]
            if z in result:assert result[z]==row
            result[z]=row;atomic(a.checkpoint,state);completed+=1
            print('tile',j,v,start,end,*row[2:],flush=True)
    assert keys==result.keys()
    total=[sum(r[i] for r in result.values()) for i in range(2,7)]
    assert total[0]==(hi-lo)//2+1
    print(json.dumps({'scope':k,'tiles':len(keys),'totals':total,
                      'closed':not(total[-1] or total[-2]),'cold':a.cold}),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('coord',help='j:v');p.add_argument('checkpoint',type=Path)
    p.add_argument('--tile',type=int,default=100000);p.add_argument('--cold',action='store_true')
    p.add_argument('--max-new',type=int,help='stop after this many newly saved tiles')
    run(p.parse_args())
