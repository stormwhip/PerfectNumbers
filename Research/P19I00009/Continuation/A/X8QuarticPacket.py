"""Keyed complete exclusion of x8 primary owner height four, not whole x8."""
import argparse,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=[2,6,2,719850697,8]
M=1314825435597615274913540679176170005577


def read(name,tool,args,cold):
    z=json.loads((HERE/name).read_bytes())
    if cold:assert z==json.loads(subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/tool),*args,'--check'],stdout=subprocess.PIPE,check=True).stdout)
    return z


def run(cold):
    x=read('X8SplitReceipt.json','Scout.py',['8'],cold);assert x['scope']==ROOT and x['owner']==M and 4 in x['open']
    a=read('X8AbundanceReceipt.json','X8Abundance.py',[],cold);assert a['scope']==ROOT+[M,4] and a['owner']==3 and a['owner_exact']==4
    s=a['scope']+[3,4]
    g=read('X8QuarticGridReceipt.json','X8QuarticGrid.py',[],cold);assert g['scope']==s and g['axes']==[558674401,81241571] and len(g['open'])==18
    t=read('X8QuarticTailReceipt.json','X8QuarticTail.py',[],cold);assert t['scope']==s and t['axes']==g['axes'] and t['live']==g['open'] and len(t['open'])==11
    p=read('X8QuarticPaidReceipt.json','X8QuarticPaid.py',[],cold);assert p['scope']==s and p['axes']==g['axes'] and p['live']==t['open'] and p['open']==[]
    assert [r['pair'] for r in p['results']]==p['live'] and all(r['scope']==s+[g['axes'][0],r['pair'][0],g['axes'][1],r['pair'][1]] and r['closed'] for r in p['results'])
    return dict(scope=a['scope'],closed=True,cold=cold,final_pairs=len(p['live']),new_original_exclusions=[])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--cold',action='store_true');op=ap.parse_args();print(json.dumps(run(op.cold),sort_keys=True))
