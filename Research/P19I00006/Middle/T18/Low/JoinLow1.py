"""Exhaust all f=1 cases by splitting v7=2 vs ≥4, then v103963."""
import argparse,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from ReplayLow import domain,prepared,prime64,B,Q,S,sigma


def run(path,*args):
    result=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*map(str,args)],
                          check=True,stdout=subprocess.PIPE)
    rows=[json.loads(line) for line in result.stdout.splitlines()]
    assert rows
    return rows[-1]


def verify():
    assert __debug__
    f=1
    g=103963
    A=prepared()[1][1]
    assert prime64(7) and prime64(g) and A%49==0 and A%g==0
    assert (S+1)//2==7**2*67*g
    assert S%4==1 and S< Q and 7%4==g%4==3
    # Both are mandatory. The other odd prime S exhausts the Euler slot.
    # Thus v7 is 2 or >=4; in the latter branch, reconstruct the full U axis.
    low=run(H/'ReplayLow.py',1,'--only',2)
    assert (low['t'],low['f'],low['axis'],low['e'],low['status'])==(18,1,7,2,'PROVED')
    square=run(H/'ReplayLow.py',1,'--large-root-square')
    assert (square['t'],square['f'],square['v7_min'],square['v103963'],square['status'])==(18,1,4,2,'PROVED')
    live,tail=domain(1,g)
    assert live==list(range(2,155,2)) and tail==310
    partial=run(H/'ReplayLow.py',1,'--large-root-high')
    assert (partial['t'],partial['f'],partial['axis'])==(18,1,g)
    module=H.parent/'Low1b'/'ReplayLow1b.py'
    supplement=run(module)
    assert supplement['f']==1 and supplement['v7_min']==4 and supplement['strict_raw_tail']==tail
    lo=set(supplement['whole_exact_v103963_cells_closed'])
    hi=set(partial['verified_exact_exponents'])
    done={2}|lo|hi
    assert done<=set(live)
    rest=sorted(set(live)-done)
    return dict(t=18,f=1,key=[19,18],status='OPEN' if rest else 'PROVED',
                whole_satellite_fiber=not rest,v7_equal_2='PROVED',v7_ge_4_axis=g,
                covered_v103963=sorted(done),remaining=rest,raw_tail=tail)


if __name__=='__main__':
    print(json.dumps(verify()),flush=True)
