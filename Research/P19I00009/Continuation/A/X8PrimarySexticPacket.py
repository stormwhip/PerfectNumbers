"""Bind the three paid spectra and exact remaining x8 primary sextic heights."""
import argparse,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent
PARTS=(('Low',(2,4,8,12,16,18,22,24,26,28,30)),('Middle',(36,38,40,42,46,50,52,56,58,60,64,66)),('High',(68,70,72,78,80,82,84,86,88)))


def replay(name,script,args,cold):
    f=H/name;z=json.loads(f.read_bytes())
    if cold:assert z==json.loads(subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/script),*args],stdout=subprocess.PIPE,check=True).stdout)
    return z


def run(cold):
    a=replay('X8PrimarySexticReceipt.json','X8PrimarySextic.py',['--check'],cold);live=a['open'];scope=a['scope'];q=a['owner'];assert scope==[2,6,2,719850697,8,1314825435597615274913540679176170005577,6] and q==3389
    assert [e for _,part in PARTS for e in part]==live
    closed=set()
    for title,part in PARTS:
        name=f'X8PrimarySexticPaid{title}Receipt.json';b=replay(name,'X8SexticPaid.py',[*map(str,part),'--check',str(H/name)],cold)
        assert b['scope']==scope and b['owner']==q and b['live']==live and [r['height'] for r in b['results']]==list(part)
        assert all(r['scope']==scope+[q,r['height']] for r in b['results'])
        done={r['height'] for r in b['results'] if r['closed']};assert b['open']==[k for k in live if k not in done]
        closed.update(done)
    return dict(scope=scope,owner=q,cold=cold,closed_heights=sorted(closed),open=[k for k in live if k not in closed],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cold',action='store_true');a=p.parse_args();print(json.dumps(run(a.cold),sort_keys=True))
