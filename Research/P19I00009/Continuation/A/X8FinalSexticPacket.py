"""Assemble complementary exact terminal height partitions for x8 fixed Euler."""
import argparse,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent
S=[2,6,2,719850697,8,1314825435597615274913540679176170005577,1,802916437042261,6,43182706001,2,26243488801,2]
Q=13166500689523
LIVE=[2,6,8,10,12,16,18,20,22,26,28,30,32]


def read(name,script,args,cold):
    z=json.loads((H/name).read_bytes())
    if cold:
        y=json.loads(subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/script),*args],stdout=subprocess.PIPE,check=True).stdout)
        assert y==z
    return z


def run(cold):
    p=read('X8SexticTailReceipt.json','X8SexticTail.py',['--check'],cold);assert p['scope']==S and p['owner']==Q and p['open']==[2]
    out=[]
    for n,l in (('Low',LIVE[:5]),('High',LIVE[5:])):
        x=read(f'X8Sextic{n}Receipt.json','X8SexticLast.py',list(map(str,l)),cold)
        assert x['scope']==S+[Q,2] and x['owner']==4548546156871 and x['live']==LIVE
        assert set(map(int,x['results']))==set(l) and x['open']==[k for k in LIVE if k not in l] and all(v['closed'] for v in x['results'].values())
        out.extend(l)
    assert out==LIVE
    return dict(scope=S,closed=True,cold=cold,new_original_exclusions=[],terminal_heights=LIVE)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--cold',action='store_true');p=a.parse_args();print(json.dumps(run(p.cold),sort_keys=True))
