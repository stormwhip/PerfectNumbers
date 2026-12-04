"""Cold coordinator for all exact satellite exponents of the t=18 fiber."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from ReplayForests import verify_join_base


def run(path,*args):
    job=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',
                        str(H/path),*args],check=True,stdout=subprocess.PIPE)
    return [json.loads(line) for line in job.stdout.splitlines()]


def verify():
    assert __debug__
    packets={1:('Low/JoinLow1.py',),2:('Low/JoinLow2.py',),4:('Low4/Replay.py',),
             22:('High/Replay.py','--f','22','--workers','8'),
             30:('High/Replay.py','--f','30','--workers','4')}
    with ThreadPoolExecutor(max_workers=6) as pool:
        basejob=pool.submit(verify_join_base)
        jobs={f:pool.submit(run,*cmd) for f,cmd in packets.items()}
        base=basejob.result()
        stored={f:job.result() for f,job in jobs.items()}
    live=set(base['closed_exact_satellite_union'])|set(base['remaining_exact_satellite'])
    covered=set(base['closed_exact_satellite_union'])
    assert len(live)==66 and len(covered)==61 and live-covered==set(packets)
    nested={}
    for f,rows in stored.items():
        row=rows[-1]
        assert (row['t'],row['f'])==(18,f)
        if f in (1,2,4):
            assert row['key']==[19,18]
            assert (row['status']=='PROVED')==row['whole_satellite_fiber']==(row['remaining']==[])
            if f==2:
                assert row['axis']==40214467387
                assert sorted(row['covered']+row['remaining'])==list(range(2,73,2))
            proved=row['whole_satellite_fiber'] is True
            if f!=2:assert proved
        else:
            assert len(row['closed'])+len(row['open'])=={22:65,30:42}[f]
            assert row['PROVED']==(row['open']==[])
            proved=row['PROVED'] is True
            if f==30:assert proved
        if proved:covered.add(f)
        else:
            if f==22:row['nested_open']=[z for z in rows[:-1] if z.get('open') or z.get('remaining')]
            nested[f]=row
    remaining=sorted(live-covered)
    assert remaining==sorted(nested)
    return {**base,'status':'OPEN' if remaining else 'PROVED','whole_fiber':not remaining,
             'whole_t_fiber_closed':not remaining,'arithmetic_live_exact_satellites':sorted(live),
             'closed_exact_satellite_union':sorted(covered),'remaining_exact_satellite':remaining,
             'open_descendants':nested}


if __name__=='__main__':
    print(json.dumps(verify()),flush=True)
