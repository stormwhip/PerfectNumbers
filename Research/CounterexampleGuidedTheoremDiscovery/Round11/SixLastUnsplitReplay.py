"""Cold standard h2 nested replay plus independently reconstructed local cuts."""
import argparse
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'Round7')]
from SixUnsplitLocal import replay as local
from AutoAbsence import verify,require


def replay(path):
    d=verify(path);require(d['first']==18 and d['key']==[7,24],'wrong root first')
    proof=d['proof'];p=proof['pivot'];mid=proof['cases']['6'];z=mid['pivot']; h2=mid['cases']['2']
    a=local()['fourth'][2];q=a['pivot']
    require(h2['pivot']==q and h2['tail']==a['tail'] and h2['domain']==a['domain'],'wrong fourth output axis')
    src=json.loads(Path(path).read_bytes()); f=src['proof']['cases']['6']['cases']['2']
    # The local replayer anchors the fixed (7,24), Q=18, P=6, Z=2
    # independently. Require that same canonical path here.
    fixture=json.loads((HERE.parent/'Round4/CompulsoryF18.json').read_bytes())
    require(p==fixture['proof']['pivot'] and z==129641 and f['pivot']==q,'wrong arithmetic prefix')
    removed=set(map(int,a['closed']))
    for k in sorted(removed):
        require(str(k) not in h2['cases'] and k in h2['missing'],'unexpected supplied arithmetic child')
        h2['cases'][str(k)]={'strict_arithmetic':True}; h2['missing'].remove(k)
        d['absence_paths'].append([(p,6),(z,2),(q,k)])
    h2['absence_closed']=sorted(set(h2['absence_closed'])|removed)
    d['open_paths']=[x for x in d['open_paths'] if not (len(x)==3 and tuple(x[0])==(p,6) and tuple(x[1])==(z,2) and x[2][0]==q and x[2][1] in removed)]
    d['h2_complete']=not any(len(x)>=2 and tuple(x[0])==(p,6) and tuple(x[1])==(z,2) for x in d['open_paths'])
    d['new_complete']=[18] if not d['open_paths'] else []
    return d

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('packet',type=Path);a=p.parse_args();print(json.dumps(replay(a.packet),indent=2))
