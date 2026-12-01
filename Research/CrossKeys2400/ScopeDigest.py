"""Cold-replay exact packet families and derive aggregate nonoverlapping coverage."""
import argparse,json,subprocess,sys,time
from ast import literal_eval
from pathlib import Path
H=Path(__file__).resolve().parent

def main():
    if not __debug__:raise SystemExit('cannot use -O')
    p=argparse.ArgumentParser();p.add_argument('--repo',required=True,type=Path);p.add_argument('--output',type=Path);p.add_argument('--without-large',action='store_true');a=p.parse_args();t0=time.monotonic()
    H0=[('Verify.py',('FiberPacket11x16.json.gz','Fiber24x11x16.json.gz','FiberPacket11x18.json.gz','Fiber10x11x18.json.gz','FiberSupplement11x18.json.gz','Fiber22x11x18.json.gz','Fiber24x11x18.json.gz','Fiber12x11x18.json.gz','Fiber04x11x18.json.gz','Fiber05x11x18.json.gz'),())]
    if not a.without_large:H0.append(('Verify.py',('FiberPacket11x4.json.gz','FiberPacket13x4.json.gz'),()))
    other=[('Full52.py','Fiber52x11x16.json.gz',()),('Full46.py','Fiber46x11x18.json.gz',()),('GenericPrice.py','Fiber42x11x18.json.gz',('--key','11:18','--fiber','42')),('GenericPrice.py','Fiber36x11x18.json.gz',('--key','11:18','--fiber','36'))]
    records={};details=[]
    for script,paths,opts in H0+other:
        argv=[sys.executable,'-I','-S','-B',str(H/script),'--repo',str(a.repo.resolve()),*opts]
        if isinstance(paths,str):argv+=['--packet',str(H/paths)]
        else:argv.extend(str(H/name) for name in paths)
        start=time.monotonic()
        run=subprocess.run(argv,capture_output=True,text=True,encoding='utf8',timeout=3600)
        assert run.returncode==0,run.stderr
        for line in run.stdout.splitlines():
            d=literal_eval(line);key=tuple(d['key']);fs=d.get('new_complete',d.get('closed'));assert fs
            old=records.setdefault(key,set());assert not old.intersection(fs);old.update(fs)
        details.append(dict(script=script,packets=paths,options=opts,seconds=round(time.monotonic()-start,3)))
    meta={(11,4):(42,211,()),(11,16):(29,47,(10,13,25,26)),(11,18):(16,37,(9,)),(13,4):(28,122,())};corpus=json.loads((a.repo/'Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json').read_bytes()); rs=[]
    for key,fs in sorted(records.items()):
        n,k,nested=meta[key]; baseline=corpus[':'.join(map(str,key))]; remaining=set(baseline['remaining'])-set(nested)-fs
        assert not fs.intersection(baseline['accepted']) and not fs.intersection(nested) and len(remaining)+len(fs)+n==k
        rs.append(dict(key=key, old=n,new=sorted(fs),after=n+len(fs),initial=k,remaining=sorted(remaining)))
    result=dict(scope='complete first fibers only',new=sum(len(v) for v in records.values()),closed_shards=0,whole_keys=0,seconds=round(time.monotonic()-t0,3),keys=rs,components=details)
    print(result)
    if a.output:
        assert a.output.resolve().parent==H;a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':main()
