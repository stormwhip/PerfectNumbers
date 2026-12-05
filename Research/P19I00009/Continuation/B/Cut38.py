"""Cold bind exact analytic exclusions to the inherited 22 open h38 prefixes."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import H38_PARENT,H38_EXPORT,P19,O,h38_frozen,registry
from Roles import T,S,screen

HERE=Path(__file__).resolve().parent
NEW={45366:(T,S,17970716453)}


def run(cold=True):
    assert __debug__
    initial=list(h38_frozen());assert len(initial)==22
    records=[x for x,_,_ in initial]
    if cold:
        with TemporaryDirectory(prefix='p19-i00009-h38-') as temp:
            out=Path(temp)/'H38ParentCold.json'
            subprocess.run([sys.executable,'-I','-S','-B',str(P19/'E/H38Last25.py'),'--frontier',str(out)],
                           check=True,capture_output=True,text=True,timeout=1200)
            raw=out.read_bytes().replace(b'\r\n',b'\n')
        assert sha256(raw).hexdigest()==H38_EXPORT
        assert json.loads(raw)['frontier']==records
    # The selected exact rows and compulsory labels are independently
    # authenticated by Domain's registry, not by discovery hints.
    O.owner_registry=registry
    accepted=[]
    for x,rows,_ in initial:
        i=x['row'];ts=NEW.get(i)
        if ts is None:continue
        z=screen(rows,ts);assert z['closed']
        evidence=dict(scope=[12,38],row=i,depth=x['depth'],seed_sha256=sha256(x['seed'].encode('ascii')).hexdigest(),price=z)
        accepted.append(i);print(json.dumps(evidence,sort_keys=True),flush=True)
    assert set(accepted)==set(NEW)
    return dict(scope=[12,38],status='OPEN',history_replayed=cold,parent_sha256=H38_PARENT,closed_rows=accepted,
                remaining=[x['row'] for x in records if x['row'] not in accepted])


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fast',action='store_true',help='check the pinned seed without replaying its historical origin')
    args=ap.parse_args()
    print(json.dumps(run(cold=not args.fast),sort_keys=True),flush=True)
