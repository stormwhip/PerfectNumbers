"""Further certified 3389-axis price leaves, beyond the frozen 46→20 packet."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X8SexticPaid as P
from X8PrimarySexticPacket import run as parent

MORE={43:(25646464295203,),67:(1025884303,540556285019)}


def run():
    b=parent(False);h=[42,60,66];assert set(h)<=set(b['open'])
    old=P.F;P.F={d:old.get(d,())+MORE.get(d,()) for d in set(old)|set(MORE)}
    try:z=P.run(h)
    finally:P.F=old
    assert z['scope']==b['scope'] and z['owner']==b['owner'] and [r['height'] for r in z['results']]==h
    closed=[r['height'] for r in z['results'] if r['closed']];assert closed==[66]
    return dict(scope=z['scope'],owner=z['owner'],live=b['open'],closed_heights=closed,open=[e for e in b['open'] if e not in closed],results=z['results'],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X8SexticMoreReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
