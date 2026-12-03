"""Discovery promotion: use static V22 verifier; ECPP generation is not trusted."""
import json
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

from Replay import HERE, R, AXIS, seed, domain, Verify, load_registry
from BigPrime import _decimal_json_subjects, certify_ecpp


def gen(n):
    work=HERE/'Work'
    digest=sha256(str(n).encode('ascii')).hexdigest()
    c=work/f'{digest}.ecpp'
    if c.exists(): return json.loads(c.read_bytes())
    script=work/f'{digest}.gp'
    script.write_text(f'print(primecert({n}))\nquit\n',encoding='ascii')
    repo=R.parent
    gp=HERE.parent/'LowKeys/Work/pari/usr/bin/gp'
    raw=subprocess.run(['wsl','-d','Ubuntu','--',gp.relative_to(repo).as_posix(),'-s','256M','-fq',
                        script.relative_to(repo).as_posix()],cwd=repo,check=True,capture_output=True,timeout=80).stdout
    rows=json.loads(raw)
    c.write_bytes(raw)
    return rows


def main():
    work=HERE/'Work'
    out=HERE/'Certificates'
    regpath=HERE/'Registry.json'
    reg=json.loads(regpath.read_bytes()) if regpath.exists() else {'schema':'V22ECPP1','ecpp':{}}
    if str(AXIS) not in reg['ecpp']:
        chain=gen(AXIS)
        assert certify_ecpp(AXIS,chain)
        reg['ecpp'].update(_decimal_json_subjects({str(AXIS):chain}))
        regpath.write_text(json.dumps(reg,indent=2)+'\n',encoding='ascii')
    vals=set(domain(AXIS)[0])
    jobs=[]
    for log in work.glob('F*.log'):
        if 'status=CLOSED_UNVERIFIED' in log.read_text(encoding='ascii'):
            path=log.with_suffix('.v22')
            f=int(path.name.split('.')[0][1:])
            assert f in vals
            jobs.append((f,path))
    for f,path in sorted(jobs,key=lambda pair:(pair[0],pair[1].stat().st_size)):
        dst=out/f'F{f}.v22'
        text=path.read_text(encoding='ascii')
        if dst.exists() and len(text)>=len(dst.read_text(encoding='ascii')): continue
        ns=sorted({int(m) for m in re.findall(r'\b[0-9]{20,}\b',text) if int(m)>=2**64 and m not in reg['ecpp']})
        try:
            new=_decimal_json_subjects({str(n):gen(n) for n in ns})
            temp=work/'Registry.tentative.json'
            nxt={'schema':'V22ECPP1','ecpp':reg['ecpp']|new}
            temp.write_text(json.dumps(nxt,indent=2)+'\n',encoding='ascii')
            result=Verify.verify_summary(seed(AXIS,f),text,registry=load_registry(temp),collect_open=False)
            assert result.proved and result.open_leaves==0
        except (ValueError,OSError,AssertionError,subprocess.SubprocessError) as ex:
            print(f,path.name,'not accepted:',repr(ex),flush=True)
            continue
        if new: regpath.write_bytes(temp.read_bytes())
        reg=nxt
        dst.write_text(text,encoding='ascii',newline='\n')
        print(f,'PROVED',result.closed_leaves,result.operators,flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    main()
