"""Verify the complete, shortest exterior h48 multiplier windows with stock GMP."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Exterior48 import bounds


def run(max_width, supplied=None, extra_owner=False, min_width=0):
    assert __debug__ and 0<=min_width<=max_width<=2_000_000 and not (supplied and extra_owner)
    if extra_owner:
        dprog=H.parent/'D/Exterior48.py'
        baseline=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(dprog),'--check','--windows'],text=True))
        result=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(dprog),'--check','--extra','--windows'],text=True))
        assert baseline['remaining']==204 and result['remaining']==150
    elif supplied is None:
        result=bounds();assert result['pairs']==204 and 10**349<int(result['qlo'])<=int(result['qhi'])<10**512
    else:
        result=json.loads(supplied.read_bytes())  # discovery only
    windows=[(j,v,int(a),int(b)) for j,v,a,b in result['windows'] if min_width<=int(b)-int(a)<=max_width]
    assert len({(j,v) for j,v,_,_ in windows})==len(windows)
    with TemporaryDirectory(prefix='p19-h48-') as d:
        exe=Path(d)/'Exterior48Windows'
        subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra',str(H/'Exterior48Windows.cpp'),'-lgmpxx','-lgmp','-o',str(exe)],check=True)
        text=''.join(f'{j} {v} {a} {b}\n' for j,v,a,b in windows)
        out=subprocess.run([str(exe)],input=text,text=True,capture_output=True,check=True)
    got=[tuple(map(int,line.split())) for line in out.stdout.splitlines()]
    assert [r[:3] for r in got]==[(j,v,(b-a)//2+1) for j,v,a,b in windows]
    dead=[(j,v) for j,v,_,_,_,em,unknown in got if not (em or unknown)]
    residual=sorted({(j,v) for j,v,_,_ in result['windows']}-set(dead))
    return {'discovery_only':supplied is not None,'tried':len(got),'exclusions':dead,
            'remaining':len(residual),'residual':residual,'results':got}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--max-width',type=int,default=400000)
    p.add_argument('--min-width',type=int,default=0)
    p.add_argument('--discovery-windows',type=Path,help='read already generated windows; not acceptance')
    p.add_argument('--extra-owner',action='store_true',help='replay D’s 150-window stronger input')
    p.add_argument('--compare',type=Path,help='compare a cold run to its frozen receipt')
    a=p.parse_args();doc=run(a.max_width,a.discovery_windows,a.extra_owner,a.min_width)
    if a.compare:
        assert not a.discovery_windows
        expected=json.loads(a.compare.read_bytes());assert expected['max_width']==a.max_width
        assert json.loads(json.dumps(doc))==expected['kernel']
    print(json.dumps(doc))
