"""Whole h78 binder. Every prior residual height has a separate exact proof."""
from pathlib import Path
import json
import subprocess
import sys

H=Path(__file__).resolve().parent


def run(name,*args):
    return subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/name),*map(str,args)],text=True)


def verify():
    assert __debug__
    check=json.loads(run('B/Check78V10.py'))
    top=854308671269
    old=check['open_prefixes']; assert old==[[[top,e]] for e in (2,4,6,8)]
    assert check['closed_prefix']==[[top,10]]
    eight=json.loads(run('B/Check78V68.py',8)); assert eight['status']=='PROVED' and eight['owner_height']==8
    six=json.loads(run('B/Emitter78V6.py','--check')); assert six['closed'] and not six['survivors']
    four=json.loads(run('F/H78V4.py','--check','--local-only'))
    assert four['scope']==[12,78,top,4] and four['closed'] and not four['pending']
    two=json.loads(run('H78V2.py','--check')); assert two['scope']==[12,78,top,2] and two['closed']
    assert all(not (r['unresolved'] or r['open']) for r in two['roles'])
    cuts={(top,h) for h in (2,4,6,8)}
    assert {tuple(row[0]) for row in old}==cuts
    return {'scope':[12,78],'status':'PROVED','height_certificates':[2,4,6,8,10],'open_prefixes':[],
            'lifted_classes_by_height':{2:sum(r['lifted_classes'] for r in two['roles']),4:four['crt_classes'],
                6:sum(r.get('crt_classes',0) for r in six['blocks'].values())}}

if __name__=='__main__':print(json.dumps(verify(),sort_keys=True))
