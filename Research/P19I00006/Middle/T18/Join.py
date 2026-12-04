"""Cold coordinator for whole-f coverage of the t=18 fiber.

Whole-f integrations are explicit. Merely adding a partial packet beneath
Low, Low4, or High never changes this receipt.
"""
import json
from pathlib import Path
import subprocess
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from ReplayForests import verify_join_base


def verify():
    assert __debug__
    base=verify_join_base()
    live=set(base['closed_exact_satellite_union'])|set(base['remaining_exact_satellite'])
    covered=set(base['closed_exact_satellite_union'])
    assert len(live)==66 and len(covered)==61 and live-covered=={1,2,4,22,30}
    job=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                        str(H/'Low4'/'Replay.py')],check=True,stdout=subprocess.PIPE)
    f4=json.loads(job.stdout.splitlines()[-1])
    assert (f4['key'],f4['t'],f4['f'])==([19,18],18,4)
    assert f4['status']=='PROVED' and f4['whole_satellite_fiber'] is True and f4['remaining']==[]
    covered.add(4)
    job=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                        str(H/'High'/'Replay.py'),'--f','30'],check=True,stdout=subprocess.PIPE)
    f30=json.loads(job.stdout.splitlines()[-1])
    assert (f30['t'],f30['f'])==(18,30)
    assert f30['PROVED'] is True and f30['open']==[] and len(f30['closed'])==42
    covered.add(30)
    job=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                        str(H/'Low'/'JoinLow1.py')],check=True,stdout=subprocess.PIPE)
    f1=json.loads(job.stdout.splitlines()[-1])
    assert (f1['key'],f1['t'],f1['f'])==([19,18],18,1)
    assert f1['status']=='PROVED' and f1['whole_satellite_fiber'] is True and f1['remaining']==[]
    covered.add(1)
    # No optional partial packet is accepted as whole-satellite evidence.
    remaining=sorted(live-covered)
    return {**base,'status':'OPEN' if remaining else 'PROVED','whole_fiber':not remaining,
            'whole_t_fiber_closed':not remaining,'arithmetic_live_exact_satellites':sorted(live),
            'closed_exact_satellite_union':sorted(covered),'remaining_exact_satellite':remaining}


if __name__=='__main__':
    receipt=verify()
    print(json.dumps(receipt),flush=True)
