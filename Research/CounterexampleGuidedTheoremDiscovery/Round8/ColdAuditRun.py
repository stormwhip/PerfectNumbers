"""Independently audit an AutoRun trace and recompute its mathematical coverage."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
R7 = HERE.parent / 'Round7'
sys.path.insert(0,str(R7))
from AutoAnchor import baseline, compose, frontier, invoke


def take(root,path):
    loc=root/path
    if not loc.is_file() or loc.is_symlink() or root not in loc.resolve().parents:
        raise ValueError(f'run input not a contained regular file: {path}')
    raw=loc.read_bytes()
    return raw,json.loads(raw)


def digest(raw):
    return sha256(raw).hexdigest()


def require(condition,why):
    if not condition:
        raise ValueError(why)


def audit(root):
    receipts=[]
    _, manifest=take(root,'Inputs.json')
    _, trace=take(root,'RunReceipt.json')
    require(trace['provenance']==manifest,'manifest/receipt differ')
    commit=manifest['commit']
    require(re.fullmatch('[0-9a-f]{40}',commit) is not None,'not a full commit hash')
    names={f'{R7.relative_to(HERE.parents[2]).as_posix()}/{stem}.py'
           for stem in ('AutoRun','AutoAnchor','AutoSearch','AutoAbsence')}
    require(manifest['source_sha256'].keys()==names,'wrong source snapshot roster')
    for name,checksum in manifest['source_sha256'].items():
        command=['git','-C',str(HERE.parents[2]),'cat-file','blob',f'{commit}:{name}']
        require(digest(subprocess.run(command,check=True,capture_output=True).stdout)==checksum,
                'source differs from committed bytes')
    start, entered=take(root,'Frontier.json')
    anchor=baseline()
    require(digest(start)==manifest['anchor_sha256'] and entered==frontier(anchor),'cold historical frontier differs')
    report_raw, report=take(root,'Artifacts/AutoSearchReport.json')
    require(report['input_sha256']==digest(start) and trace['producer_log_sha256']==digest(report_raw),
            'search provenance differs')
    require(not any(report['discovery'][k] for k in ('historical_books','historical_forests')),
            'nonempty forbidden discovery inputs')
    args=manifest['arguments']
    require(len(args)==8 and args[::2]==['--nodes','--seconds','--passes','--max-depth'], 'unexpected frozen arguments')
    require(all(int(v)==report['budget'][k] for k,v in zip(('nodes','seconds','passes','max_depth'),args[1::2])),
            'producer parameters differ')
    _, names=take(root,'Artifacts/Packets.json')
    records=report['packets']
    require(type(names) is list and all(type(n) is str and re.fullmatch(r'AutoSearchPacketF\d+N\d+\.json',n) for n in names),
            'invalid packet names')
    require(len(set(names))==len(names) and names==[d['packet'] for d in records if d['verified']] and trace['packets'].keys()==set(names),
            'packet roster differs')
    for name in names:
        path=root/'Artifacts'/name
        raw,_=take(root,f'Artifacts/{name}')
        require(digest(raw)==trace['packets'][name],'packet differs from frozen run')
        receipts.append(invoke(R7/'AutoAbsence.py',path))
    result=compose(anchor,receipts)
    for k,v in result.items():
        require(json.loads(json.dumps(v))==trace[k], f'coverage differs: {k}')
    return {**result,'algorithm_source':commit,'verified_packets':len(names),
            'attempted_nodes':len(report['nodes']), 'producer_stop':report['stop'],
            'trace_consistent':True}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=Path)
    args=p.parse_args()
    print(json.dumps(audit(args.run.resolve()),indent=2))
