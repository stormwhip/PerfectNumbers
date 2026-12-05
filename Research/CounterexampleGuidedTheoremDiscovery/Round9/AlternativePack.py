"""Compact a strict Alternative candidate and obtain standalone PARI ECPP proofs."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round3'))
from RarePack import compact


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('candidate',type=Path)
    p.add_argument('--gp',default='/home/storm/opt/p19-tools/usr/bin/gp')
    args=p.parse_args()
    data=json.loads(args.candidate.read_bytes())
    rows=[tuple(x) for x in data['rows']]
    node=compact(rows,data['candidate'])
    rs,edges=node['roots'],node['owners']
    want={q for q in rs+[q for q,_ in edges] if q>=2**64}
    print('compact roots',len(rs),'owners',len(edges),'ECPP',len(want),flush=True)
    if want:
        text='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in sorted(want))
        result=subprocess.run(['wsl','-d','Ubuntu','--',args.gp,'-fq','-s','128M'],input=text,
                              text=True,capture_output=True,check=True,timeout=180)
        chains=[json.loads(x) for x in result.stdout.splitlines()]
        if not all(c and type(c) is list for c in chains) or len(chains)!=len(want) or {c[0][0] for c in chains}!=want:
            raise ValueError('missing ECPP subject: '+result.stderr)
    else:
        chains=[]
    dest=HERE/(args.candidate.stem.replace('Candidate','Proof')+'.json')
    dest.write_text(json.dumps({'key':[13,4],'rows':data['rows'],'forest':node,
                                'ecpp':{str(c[0][0]):c for c in chains}},indent=2)+'\n',encoding='ascii')
    print(dest.name,flush=True)


if __name__=='__main__': main()
