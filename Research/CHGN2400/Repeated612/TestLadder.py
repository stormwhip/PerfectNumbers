"""Isolated arithmetic mutation tests for all multiplicity levels."""
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyLadder import HERE,load,require,verify_record


def rejects(r,msg):
    try:verify_record(r)
    except ValueError as e:require(msg in str(e),str(e))
    else:raise ValueError(f'invalid record passed: {msg}')


def main():
    sys.set_int_max_str_digits(0)
    records=load(HERE/'Certificate.json.gz')
    for r in records:
        m,b,_=verify_record(r)
        a=deepcopy(r);a['classes'].pop();rejects(a,'missing class')
        a=deepcopy(r)
        if m==1:
            a['classes'][0].pop();rejects(a,'missing direct or reciprocal side')
            continue
        a['classes'][0].pop();rejects(a,'coverage gap')
        a=deepcopy(r);a['classes'][0].insert(0,a['classes'][0][0]);rejects(a,'invalid endpoint or overlap')
        a=deepcopy(r)
        sub=next(w for ws in a['classes'] for w in ws if w[1]!='direct')
        sub[1][2][0]+=1;rejects(a,'not in the integer row lattice')
        a=deepcopy(r)
        sub=next(w for ws in a['classes'] for w in ws if w[1]!='direct')
        sub[1][2]=[0]*sub[1][0];rejects(a,'strict norm failed')
        print('PASS tamper controls',m,b,flush=True)


if __name__=='__main__':main()
